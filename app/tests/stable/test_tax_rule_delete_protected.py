from unittest.mock import patch

import pytest
from django.contrib.messages import get_messages
from django.db.models import ProtectedError, RestrictedError
from django.urls import reverse
from django_scopes import scope

from eventyay.base.models import TaxRule


@pytest.mark.django_db
@pytest.mark.parametrize('error_type', [ProtectedError, RestrictedError])
def test_tax_delete_reports_restricted_plugin_relation(event, organizer_client, error_type):
    with scope(event=event):
        rule = TaxRule.objects.create(event=event, name='VAT', rate=20)
    url = reverse(
        'control:event.settings.tax.delete',
        kwargs={'organizer': event.organizer.slug, 'event': event.slug, 'rule': rule.pk},
    )
    with patch.object(TaxRule, 'delete', side_effect=error_type('in use', set())):
        response = organizer_client.post(url)

    assert response.status_code == 302
    assert any('in use and cannot be deleted' in str(message) for message in get_messages(response.wsgi_request))
    with scope(event=event):
        assert TaxRule.objects.filter(pk=rule.pk).exists()
