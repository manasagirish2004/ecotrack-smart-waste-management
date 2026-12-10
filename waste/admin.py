from django.contrib import admin
from django.utils.html import format_html

from .models import BinFillReading, RecyclingCenter, SmartBin, WasteCategory


@admin.register(WasteCategory)
class WasteCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'swatch', 'is_recyclable', 'is_hazardous')
    list_filter = ('is_recyclable', 'is_hazardous')
    search_fields = ('name', 'code')
    prepopulated_fields = {'code': ('name',)}

    def swatch(self, obj):
        return format_html(
            '<span style="display:inline-block;width:14px;height:14px;border-radius:3px;'
            'background:{};margin-right:6px;border:1px solid #ccc;"></span>{}',
            obj.color_code, obj.color_code,
        )
    swatch.short_description = 'Color'


class BinFillReadingInline(admin.TabularInline):
    model = BinFillReading
    extra = 0
    max_num = 5
    ordering = ('-recorded_at',)
    readonly_fields = ('recorded_at',)


@admin.register(SmartBin)
class SmartBinAdmin(admin.ModelAdmin):
    list_display = ('bin_code', 'location_name', 'area', 'category', 'fill_bar', 'status', 'last_collected_at')
    list_filter = ('status', 'category', 'area')
    search_fields = ('bin_code', 'location_name', 'address', 'area')
    autocomplete_fields = ('category',)
    inlines = (BinFillReadingInline,)
    actions = ['mark_collected']

    def fill_bar(self, obj):
        color = '#e53935' if obj.current_fill_level >= 80 else '#fb8c00' if obj.current_fill_level >= 50 else '#43a047'
        return format_html(
            '<div style="background:#eee;width:100px;border-radius:4px;overflow:hidden;">'
            '<div style="background:{};width:{}%;color:#fff;font-size:11px;text-align:center;">{}%</div></div>',
            color, obj.current_fill_level, obj.current_fill_level,
        )
    fill_bar.short_description = 'Fill level'

    @admin.action(description='Mark selected bins as just collected (reset fill level)')
    def mark_collected(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(current_fill_level=0, last_collected_at=timezone.now())
        self.message_user(request, f'{updated} bin(s) marked as collected.')


@admin.register(BinFillReading)
class BinFillReadingAdmin(admin.ModelAdmin):
    list_display = ('bin', 'fill_level', 'battery_level', 'recorded_at')
    list_filter = ('bin__area',)
    date_hierarchy = 'recorded_at'


@admin.register(RecyclingCenter)
class RecyclingCenterAdmin(admin.ModelAdmin):
    list_display = ('name', 'area', 'contact_phone', 'is_active')
    list_filter = ('is_active', 'area')
    search_fields = ('name', 'address', 'area')
    filter_horizontal = ('accepted_categories',)
