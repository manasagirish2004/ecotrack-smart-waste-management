from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from core.intelligence import segregation_tip
from .models import RecyclingCenter, SmartBin, WasteCategory


def bin_list(request):
    bins = SmartBin.objects.select_related('category').all()

    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    area = request.GET.get('area', '')
    status = request.GET.get('status', '')

    if query:
        bins = bins.filter(
            Q(bin_code__icontains=query) | Q(location_name__icontains=query) | Q(address__icontains=query)
        )
    if category:
        bins = bins.filter(category__code=category)
    if area:
        bins = bins.filter(area=area)
    if status:
        bins = bins.filter(status=status)

    paginator = Paginator(bins, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'categories': WasteCategory.objects.all(),
        'areas': SmartBin.objects.values_list('area', flat=True).distinct().order_by('area'),
        'statuses': SmartBin.Status.choices,
        'query': query,
        'selected_category': category,
        'selected_area': area,
        'selected_status': status,
        'total_bins': SmartBin.objects.count(),
        'urgent_bins': SmartBin.objects.filter(current_fill_level__gte=80).count(),
    }
    return render(request, 'waste/bin_list.html', context)


def bin_detail(request, pk):
    bin_obj = get_object_or_404(SmartBin.objects.select_related('category'), pk=pk)
    recent_readings = bin_obj.readings.all()[:10]
    tip = segregation_tip(bin_obj.category)
    return render(request, 'waste/bin_detail.html', {
        'bin': bin_obj, 'recent_readings': recent_readings, 'tip': tip,
    })


def category_list(request):
    categories = WasteCategory.objects.all()
    return render(request, 'waste/category_list.html', {'categories': categories})


def category_detail(request, code):
    category = get_object_or_404(WasteCategory, code=code)
    bins = category.bins.all()[:12]
    centers = category.recycling_centers.filter(is_active=True)
    return render(request, 'waste/category_detail.html', {
        'category': category, 'bins': bins, 'centers': centers,
    })


def recycling_list(request):
    centers = RecyclingCenter.objects.filter(is_active=True).prefetch_related('accepted_categories')
    query = request.GET.get('q', '').strip()
    if query:
        centers = centers.filter(Q(name__icontains=query) | Q(area__icontains=query) | Q(address__icontains=query))
    paginator = Paginator(centers, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'waste/recycling_list.html', {'page_obj': page_obj, 'query': query})


def recycling_detail(request, pk):
    center = get_object_or_404(RecyclingCenter.objects.prefetch_related('accepted_categories'), pk=pk)
    return render(request, 'waste/recycling_detail.html', {'center': center})
