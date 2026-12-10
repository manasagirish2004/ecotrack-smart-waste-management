from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Notification, Redemption, RewardItem, RewardTransaction


@login_required
def notification_list(request):
    notifications = request.user.notifications.all()
    return render(request, 'engagement/notifications.html', {'notifications': notifications})


@login_required
def notification_mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save(update_fields=['is_read'])
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok'})
    return redirect('engagement:notifications')


@login_required
def notification_mark_all_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    messages.success(request, 'All notifications marked as read.')
    return redirect('engagement:notifications')


@login_required
def rewards_dashboard(request):
    transactions = request.user.reward_transactions.all()[:20]
    items = RewardItem.objects.filter(is_active=True, stock__gt=0)
    redemptions = request.user.redemptions.select_related('item').all()[:10]
    return render(request, 'engagement/rewards.html', {
        'transactions': transactions,
        'items': items,
        'redemptions': redemptions,
        'balance': request.user.profile.points_balance,
    })


@login_required
def redeem_item(request, pk):
    item = get_object_or_404(RewardItem, pk=pk, is_active=True)
    profile = request.user.profile
    if request.method == 'POST':
        if profile.points_balance < item.points_required:
            messages.error(request, 'You do not have enough points to redeem this item.')
        elif item.stock <= 0:
            messages.error(request, 'This item is out of stock.')
        else:
            RewardTransaction.objects.create(
                user=request.user, points=item.points_required,
                transaction_type=RewardTransaction.Type.REDEEMED,
                reason=f'Redeemed: {item.name}',
            )
            item.stock -= 1
            item.save(update_fields=['stock'])
            Redemption.objects.create(user=request.user, item=item)
            Notification.objects.create(
                user=request.user, title='Reward redeemed',
                message=f'You redeemed "{item.name}" for {item.points_required} points.',
                notification_type=Notification.Type.REWARD,
            )
            messages.success(request, f'You redeemed {item.name}!')
    return redirect('engagement:rewards')
