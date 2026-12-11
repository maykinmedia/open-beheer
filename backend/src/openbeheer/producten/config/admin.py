from django.contrib import admin

from solo.admin import SingletonModelAdmin

from .models import ProductAPIConfig


@admin.register(ProductAPIConfig)
class ProductAPIConfigAdmin(SingletonModelAdmin):
    pass
