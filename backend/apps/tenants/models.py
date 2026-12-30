from django.db import models


class TenantManager(models.Manager):
    def for_tenant(self, merchant):
        return self.get_queryset().filter(merchant=merchant)


class TenantScopedModel(models.Model):
    merchant = models.ForeignKey("merchants.Merchant", on_delete=models.CASCADE)

    objects = TenantManager()

    class Meta:
        abstract = True
