from django.contrib import admin
from .models import Article, Ticket, Event

admin.site.register(Article)


@admin.register(Ticket, Event)
class ReadOnly(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
