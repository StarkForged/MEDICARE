from django.contrib import admin
from .models import Hospital, Client, Worker, Shift, UserProfile

admin.site.register(Hospital)
admin.site.register(Client)
admin.site.register(Worker)
admin.site.register(Shift)
admin.site.register(UserProfile)
