from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.intelligence import compute_pickup_priority, optimize_stop_order
from engagement.models import Notification, RewardTransaction
from .forms import ComplaintForm, PickupRequestForm
from .models import Complaint, CollectionRoute, PickupRequest, RouteStop


# ---------------------------------------------------------------------------
# Pickup requests
# ---------------------------------------------------------------------------
@login_required
def request_list(request):
    qs = PickupRequest.objects.select_related('category').all()
    if not request.user.profile.is_city_admin:
        qs = qs.filter(resident=request.user)

    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)

    paginator = Paginator(qs, 8)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'operations/request_list.html', {
        'page_obj': page_obj, 'statuses': PickupRequest.Status.choices, 'selected_status': status,
    })


@login_required
def request_create(request):
    if request.method == 'POST':
        form = PickupRequestForm(request.POST, request.FILES)
        if form.is_valid():
            pickup = form.save(commit=False)
            pickup.resident = request.user
            pickup.area = form.cleaned_data.get('area') or request.user.profile.area
            pickup.priority = compute_pickup_priority(
                pickup.category, pickup.preferred_date, timezone.localdate())
            pickup.save()
            Notification.objects.create(
                user=request.user,
                title='Pickup request submitted',
                message=f'Your {pickup.category.name} pickup request has been received and is '
                        f'{pickup.get_priority_display().lower()} priority.',
                notification_type=Notification.Type.PICKUP,
                link=pickup.get_absolute_url(),
            )
            messages.success(request, 'Pickup request submitted successfully.')
            return redirect('operations:request_detail', pk=pickup.pk)
    else:
        form = PickupRequestForm()
    return render(request, 'operations/request_form.html', {'form': form})


@login_required
def request_detail(request, pk):
    pickup = get_object_or_404(PickupRequest.objects.select_related('category', 'resident'), pk=pk)
    if pickup.resident != request.user and not request.user.profile.is_city_admin:
        messages.error(request, 'You do not have permission to view that request.')
        return redirect('operations:request_list')
    return render(request, 'operations/request_detail.html', {
        'pickup': pickup,
        'cancelable_statuses': [PickupRequest.Status.PENDING, PickupRequest.Status.SCHEDULED],
    })


@login_required
def request_cancel(request, pk):
    pickup = get_object_or_404(PickupRequest, pk=pk)
    if pickup.resident != request.user:
        messages.error(request, 'You do not have permission to cancel that request.')
        return redirect('operations:request_list')
    if request.method == 'POST' and pickup.status in (PickupRequest.Status.PENDING, PickupRequest.Status.SCHEDULED):
        pickup.status = PickupRequest.Status.CANCELLED
        pickup.save(update_fields=['status', 'updated_at'])
        messages.info(request, 'Pickup request cancelled.')
    return redirect('operations:request_detail', pk=pk)


# ---------------------------------------------------------------------------
# Collection routes (collector view)
# ---------------------------------------------------------------------------
@login_required
def route_list(request):
    qs = CollectionRoute.objects.select_related('vehicle', 'driver', 'category')
    if request.user.profile.is_collector:
        qs = qs.filter(driver=request.user)
    elif not request.user.profile.is_city_admin:
        qs = qs.none()

    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)

    paginator = Paginator(qs, 8)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'operations/route_list.html', {
        'page_obj': page_obj, 'statuses': CollectionRoute.Status.choices, 'selected_status': status,
    })


@login_required
def route_detail(request, pk):
    route = get_object_or_404(
        CollectionRoute.objects.select_related('vehicle', 'driver', 'category'), pk=pk)
    if request.user.profile.is_collector and route.driver != request.user:
        messages.error(request, 'This route is not assigned to you.')
        return redirect('operations:route_list')
    stops = route.stops.select_related('bin', 'bin__category').order_by('sequence_order')
    return render(request, 'operations/route_detail.html', {'route': route, 'stops': stops})


@login_required
def route_optimize(request, pk):
    """Re-order a route's stops using the rule-based nearest-neighbour heuristic."""
    route = get_object_or_404(CollectionRoute, pk=pk)
    if not (request.user.profile.is_city_admin or route.driver == request.user):
        messages.error(request, 'You do not have permission to optimize this route.')
        return redirect('operations:route_list')

    stops = list(route.stops.select_related('bin'))
    bins = [s.bin for s in stops]
    ordered_bins = optimize_stop_order(bins)
    bin_to_stop = {s.bin_id: s for s in stops}
    for index, b in enumerate(ordered_bins, start=1):
        stop = bin_to_stop[b.id]
        stop.sequence_order = index
        stop.save(update_fields=['sequence_order'])
    messages.success(request, 'Route stops re-ordered using the smart routing engine.')
    return redirect('operations:route_detail', pk=pk)


@login_required
def stop_mark_collected(request, stop_id):
    stop = get_object_or_404(RouteStop.objects.select_related('route', 'bin'), pk=stop_id)
    if not (request.user.profile.is_city_admin or stop.route.driver == request.user):
        messages.error(request, 'You do not have permission to update this stop.')
        return redirect('operations:route_list')

    if request.method == 'POST':
        stop.status = RouteStop.Status.COLLECTED
        stop.collected_at = timezone.now()
        stop.save(update_fields=['status', 'collected_at'])

        stop.bin.current_fill_level = 0
        stop.bin.last_collected_at = timezone.now()
        stop.bin.save(update_fields=['current_fill_level', 'last_collected_at'])

        if stop.route.stops.exclude(status=RouteStop.Status.PENDING).count() == stop.route.total_stops:
            stop.route.status = CollectionRoute.Status.COMPLETED
            stop.route.save(update_fields=['status'])

        messages.success(request, f'{stop.bin.bin_code} marked as collected.')
    return redirect('operations:route_detail', pk=stop.route.pk)


# ---------------------------------------------------------------------------
# Complaints
# ---------------------------------------------------------------------------
@login_required
def complaint_list(request):
    qs = Complaint.objects.select_related('related_bin')
    if not request.user.profile.is_city_admin:
        qs = qs.filter(reporter=request.user)
    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)
    paginator = Paginator(qs, 8)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'operations/complaint_list.html', {
        'page_obj': page_obj, 'statuses': Complaint.Status.choices, 'selected_status': status,
    })


@login_required
def complaint_create(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.reporter = request.user
            complaint.save()
            RewardTransaction.objects.create(
                user=request.user, points=5, transaction_type=RewardTransaction.Type.EARNED,
                reason='Reported a civic issue via EcoTrack',
            )
            messages.success(request, 'Complaint submitted. Thanks for helping keep the city clean! (+5 points)')
            return redirect('operations:complaint_detail', pk=complaint.pk)
    else:
        form = ComplaintForm()
    return render(request, 'operations/complaint_form.html', {'form': form})


@login_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint.objects.select_related('related_bin', 'reporter'), pk=pk)
    if complaint.reporter != request.user and not request.user.profile.is_city_admin:
        messages.error(request, 'You do not have permission to view that complaint.')
        return redirect('operations:complaint_list')
    return render(request, 'operations/complaint_detail.html', {'complaint': complaint})
