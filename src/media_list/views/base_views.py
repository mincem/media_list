from django.db import transaction
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views import generic
from django.views.decorators.csrf import ensure_csrf_cookie
from extra_views import CreateWithInlinesView, UpdateWithInlinesView

from ..data_fetchers import ExternalItemFetcher, ExternalItemFetchError
from ..id_finders import ExternalIDFinder, ExternalIDFindError


class LandingView(generic.TemplateView):
    template_name = 'media_list/landing.html'


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CollectionView(generic.ListView):
    # Relations each row reads, prefetched so the page runs the same number of queries however many rows it has.
    # The source and the external info are always loaded; subclasses add what their template reads beyond that.
    prefetch_fields = ()

    def get_queryset(self):
        return super().get_queryset().select_related(
            "source", self.model.external_info_field
        ).prefetch_related(*self.prefetch_fields)

    def get_sources(self):
        if not self.model.source_class:
            return []
        return self.model.source_class.objects.all()

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            sources=self.get_sources(),
            series_id=self.kwargs.get('pk'),
            **kwargs
        )


class ListView(CollectionView):
    def get_template_names(self):
        return [f"media_list/categories/{self.model.category.path}/list.html"]


class GridView(CollectionView):
    def get_template_names(self):
        return [f"media_list/categories/{self.model.category.path}/grid.html"]


class DetailView(generic.DetailView):
    def get_template_names(self):
        return [f"media_list/categories/{self.model.category.path}/detail.html"]


class FetchExternalIDView(DetailView):
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        item = self.get_object()
        try:
            item.external_id = ExternalIDFinder.for_item(item).find_id()
        except ExternalIDFindError as error:
            return HttpResponse(str(error), status=502, content_type="text/plain")
        item.save()
        return super().get(request, *args, **kwargs)


class FetchExternalItemView(DetailView):
    """Gets the item's external info, or refreshes it if it already has some."""
    http_method_names = ["post"]

    def post(self, request, *args, **kwargs):
        try:
            ExternalItemFetcher.for_item(self.get_object()).fetch()
        except ExternalItemFetchError as error:
            return HttpResponse(str(error), status=502, content_type="text/plain")
        return super().get(request, *args, **kwargs)


class CreateView(CreateWithInlinesView):
    def get_template_names(self):
        return [f"media_list/categories/{self.model.category.path}/create.html"]

    def get_success_url(self):
        if "add_another" in self.request.POST:
            return reverse_lazy(f"categories:{self.model.category.path}:create")
        return reverse_lazy(f"categories:{self.model.category.path}:list", kwargs={"pk": self.object.id})


class EditView(UpdateWithInlinesView):
    def get_template_names(self):
        return [f"media_list/categories/{self.model.category.path}/edit.html"]

    def get_success_url(self):
        return reverse_lazy(f"categories:{self.model.category.path}:list", kwargs={"pk": self.object.id})


class EditFieldsView(generic.UpdateView):
    category = None

    def get_success_url(self):
        return reverse_lazy(
            f"categories:{self.get_category().path}:detail",
            kwargs={"pk": self.object.id}
        )

    def get_category(self):
        if self.category:
            return self.category
        if self.model and self.model.category:
            return self.model.category
        raise NotImplementedError


class EditInterestView(EditFieldsView):
    fields = ['interest']


class EditTitleView(EditFieldsView):
    fields = ['title']


class EditAlternateTitleView(EditFieldsView):
    fields = ['alternate_title']


class DeleteView(generic.DeleteView):
    """Deletes the item, and its external info unless another item uses it."""
    template_name = "media_list/categories/base/confirm_delete.html"

    def form_valid(self, form):
        info = self.object.external_info
        with transaction.atomic():
            response = super().form_valid(form)
            if info is not None:
                ExternalItemFetcher.class_for(self.object).delete_info_if_unused(self.model, info)
        return response

    def get_success_url(self):
        return reverse_lazy(f"categories:{self.model.category.path}:list")


class SwapTitlesView(DetailView):
    def get(self, request, *args, **kwargs):
        self.get_object().swap_titles()
        return super().get(self, request, *args, **kwargs)
