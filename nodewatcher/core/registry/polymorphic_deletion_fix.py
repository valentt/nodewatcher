from django.db.models import deletion, query


# Django's Collector assumes that every batch of objects it collects is homogeneous
# (it reads the model from the first object). Polymorphic querysets return instances
# of different subclasses, so cascade deletion of polymorphic models would register
# all of them under the first subclass and miss the others' parents and relations.
# See: https://code.djangoproject.com/ticket/23076
#
# Instead of copying Collector internals (which change between Django versions and
# broke deletion on Django 4.2), we split a mixed batch by concrete class and hand
# each homogeneous group to Django's own collect().
_original_collect = deletion.Collector.collect


def collect(self, objs, *args, **kwargs):
    if isinstance(objs, query.QuerySet) and self.can_fast_delete(objs):
        return _original_collect(self, objs, *args, **kwargs)

    groups = {}
    for obj in objs:
        groups.setdefault(obj.__class__, []).append(obj)

    if len(groups) <= 1:
        return _original_collect(self, objs, *args, **kwargs)

    for group in groups.values():
        _original_collect(self, group, *args, **kwargs)


collect.__doc__ = _original_collect.__doc__
deletion.Collector.collect = collect
