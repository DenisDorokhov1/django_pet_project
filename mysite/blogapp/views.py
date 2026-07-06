from django.shortcuts import render
from .models import Article

from django.contrib.syndication.views import Feed
from django.views.generic import ListView, DetailView
from django.urls import reverse, reverse_lazy


class ArticlesListView(ListView):
    queryset = Article.objects.filter(published_at__isnull=False).order_by(
        "-published_at"
    )
    context_object_name = "articles"


class ArticleDetailView(DetailView):
    model = Article


class LatestArticlesFeed(Feed):
    "Через RSS позволяет смотреть ленту со всеми статьями, словно лента новостей"

    title = "Blog articles (latest)"
    description = "Updates on changes and additions blog articles"
    link = reverse_lazy("blogapp:articles")

    def items(self):
        return Article.objects.filter(published_at__isnull=False).order_by(
            "-published_at"
        )[:5]

    def item_title(self, item: Article):
        return item.title

    def item_description(self, item: Article):
        return item.body[:200]


#    этот же метод можно прописать сразу у модели Article
    # def item_link(self, item: Article):
    #     return reverse("blogapp:article", kwargs={"pk": item.pk})
