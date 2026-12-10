from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from waste.models import RecyclingCenter, SmartBin, WasteCategory


class StaticViewSitemap(Sitemap):
    priority = 0.6
    changefreq = 'weekly'

    def items(self):
        return ['core:home', 'waste:bin_list', 'waste:category_list', 'waste:recycling_list']

    def location(self, item):
        return reverse(item)


class SmartBinSitemap(Sitemap):
    priority = 0.5
    changefreq = 'daily'

    def items(self):
        return SmartBin.objects.filter(status='active')

    def location(self, obj):
        return obj.get_absolute_url()


class WasteCategorySitemap(Sitemap):
    priority = 0.4
    changefreq = 'monthly'

    def items(self):
        return WasteCategory.objects.all()

    def location(self, obj):
        return obj.get_absolute_url()


class RecyclingCenterSitemap(Sitemap):
    priority = 0.4
    changefreq = 'monthly'

    def items(self):
        return RecyclingCenter.objects.filter(is_active=True)

    def location(self, obj):
        return obj.get_absolute_url()


sitemaps = {
    'static': StaticViewSitemap,
    'bins': SmartBinSitemap,
    'categories': WasteCategorySitemap,
    'recycling': RecyclingCenterSitemap,
}
