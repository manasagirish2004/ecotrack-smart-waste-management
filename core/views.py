from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.template import loader

from engagement.models import Notification
from operations.models import CollectionRoute, Complaint, PickupRequest
from waste.models import RecyclingCenter, SmartBin, WasteCategory
from .intelligence import bins_needing_attention, build_admin_insights


def home(request):
    context = {
        'total_bins': SmartBin.objects.count(),
        'active_bins': SmartBin.objects.filter(status=SmartBin.Status.ACTIVE).count(),
        'categories': WasteCategory.objects.all()[:6],
        'recycling_centers': RecyclingCenter.objects.filter(is_active=True).count(),
        'featured_bins': SmartBin.objects.select_related('category').order_by('-current_fill_level')[:4],
    }
    return render(request, 'core/home.html', context)


def about(request):
    return render(request, 'core/about.html')


@login_required
def dashboard(request):
    profile = request.user.profile

    if profile.is_city_admin:
        insights = build_admin_insights(
            SmartBin.objects.select_related('category'),
            PickupRequest.objects.all(),
            Complaint.objects.all(),
        )
        context = {
            'role': 'admin',
            'insights': insights,
            'total_bins': SmartBin.objects.count(),
            'total_requests': PickupRequest.objects.count(),
            'total_complaints': Complaint.objects.count(),
            'active_routes': CollectionRoute.objects.exclude(status=CollectionRoute.Status.COMPLETED).count(),
            'recent_requests': PickupRequest.objects.select_related('resident', 'category')[:6],
            'recent_complaints': Complaint.objects.select_related('reporter')[:6],
        }
        return render(request, 'core/dashboard_admin.html', context)

    if profile.is_collector:
        routes = CollectionRoute.objects.filter(driver=request.user).exclude(
            status=CollectionRoute.Status.COMPLETED)
        context = {
            'role': 'collector',
            'routes': routes,
            'completed_routes': CollectionRoute.objects.filter(
                driver=request.user, status=CollectionRoute.Status.COMPLETED).count(),
        }
        return render(request, 'core/dashboard_collector.html', context)

    # resident
    my_requests = PickupRequest.objects.filter(resident=request.user)[:5]
    my_complaints = Complaint.objects.filter(reporter=request.user)[:5]
    nearby_bins = bins_needing_attention(
        SmartBin.objects.filter(area=profile.area) if profile.area else SmartBin.objects.none())
    context = {
        'role': 'resident',
        'my_requests': my_requests,
        'my_complaints': my_complaints,
        'nearby_bins': nearby_bins[:5],
        'points_balance': profile.points_balance,
        'unread_notifications': Notification.objects.filter(user=request.user, is_read=False)[:5],
    }
    return render(request, 'core/dashboard_resident.html', context)


def robots_txt(request):
    lines = [
        'User-agent: *',
        'Allow: /',
        'Disallow: /accounts/',
        'Disallow: /ops/',
        'Disallow: /engage/',
        'Disallow: /admin/',
        '',
        'Sitemap: /sitemap.xml',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')


def error_404(request, exception=None):
    template = loader.get_template('errors/404.html')
    return HttpResponse(template.render({}, request), status=404)


def error_500(request):
    template = loader.get_template('errors/500.html')
    return HttpResponse(template.render({}, request), status=500)
