from typing import Any
from collections.abc import Mapping


class DataMixin:
    title_page: str | None = None
    paginate_by: int | None = 5
    allow_empty: bool = True
    extra_context: Mapping[str, Any] | None = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        extra_context = dict(self.extra_context or {})

        if self.title_page:
            extra_context["title"] = self.title_page

        self.extra_context = extra_context

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page

        context.update(kwargs)

        return context
