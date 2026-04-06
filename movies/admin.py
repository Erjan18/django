from django.contrib import admin
from .models import Movie, Category, Rating


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['movie', 'user', 'value']
    list_filter = ['value']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['title', 'get_categories', 'release_year', 'recommended']
    list_filter = ['categories', 'release_year', 'recommended']
    search_fields = ['title', 'description']
    filter_horizontal = ['categories']  # красивый виджет для выбора жанров

    def get_categories(self, obj):
        return ", ".join([c.name for c in obj.categories.all()])
    get_categories.short_description = 'Жанры'
