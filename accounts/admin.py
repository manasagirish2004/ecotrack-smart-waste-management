from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import Profile


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    fk_name = 'user'
    extra = 0
    fields = ('role', 'phone', 'address', 'city', 'pincode', 'area', 'profile_image',
              'points_balance', 'is_verified')


class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_role')
    list_select_related = ('profile',)

    def get_role(self, instance):
        return instance.profile.get_role_display() if hasattr(instance, 'profile') else '-'
    get_role.short_description = 'Role'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'city', 'area', 'points_balance', 'is_verified', 'created_at')
    list_filter = ('role', 'city', 'is_verified')
    search_fields = ('user__username', 'user__email', 'phone', 'area')
    autocomplete_fields = ('user',)


admin.site.unregister(User)
admin.site.register(User, UserAdmin)

admin.site.site_header = 'EcoTrack SWMS Administration'
admin.site.site_title = 'EcoTrack Admin'
admin.site.index_title = 'Smart Waste Management System — Control Panel'
