from django.contrib import admin
from django.utils.html import format_html
from .models import Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'show_icon', 'name_uz', 'type', 'color_tag', 'is_default', 'user')
    list_filter = ('type', 'is_default', 'user')
    search_fields = ('name_uz', 'name_en', 'name_ru')

    def show_icon(self, obj):
        if obj.icon:
            return format_html('<img src="{}" style="width: 30px; height: 30px; border-radius: 5px;" />', obj.icon.url)
        return "No Icon"
    show_icon.short_description = "Icon"

    def color_tag(self, obj):
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 10px; font-size: 10px;">{}</span>',
            obj.color, obj.color
        )
    color_tag.short_description = "Rang"