class DataMixin:
    title_page = None
    paginate_by = 5
    allow_empty = True
    extra_context = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.extra_context = self.extra_context.copy()

        if self.title_page:
            self.extra_context["title"] = self.title_page

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page

        context.update(kwargs)

        return context
