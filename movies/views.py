from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Avg
from django.contrib.auth.decorators import login_required

from .models import Movie, Category, Comment, Rating
from .forms import CommentForm, RatingForm

def movie_list(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category')

    movies = Movie.objects.all()

    if query:
        # Если есть точное совпадение по названию — редиректим
        exact_match = Movie.objects.filter(title__iexact=query).first()
        if exact_match:
            return redirect('movie_detail', pk=exact_match.pk)

        # Если не точное, то фильтруем по вхождению
        movies = movies.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query)
        )

    if category_id:
        movies = movies.filter(categories__id=category_id)

    categories = Category.objects.all()
    recommended = Movie.objects.filter(recommended=True)[:3]

    return render(request, 'movies/movie_list.html', {
        'movies': movies,
        'categories': categories,
        'recommended': recommended,
    })

def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    comments = movie.comments.all().order_by('-created_at')

    # Похожие фильмы по жанру
    related_movies = Movie.objects.filter(
        categories__in=movie.categories.all()
    ).exclude(id=movie.id).distinct()[:3]

    # 🎯 Комментарий
    comment_form = None
    if request.user.is_authenticated:
        if request.method == 'POST' and 'comment_submit' in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.movie = movie
                comment.user = request.user
                comment.save()
                return redirect('movie_detail', pk=pk)
        else:
            comment_form = CommentForm()

    # ⭐ Оценка
    rating_form = None
    user_rating = None
    if request.user.is_authenticated:
        user_rating = Rating.objects.filter(movie=movie, user=request.user).first()
        if request.method == 'POST' and 'rate_submit' in request.POST:
            rating_form = RatingForm(request.POST, instance=user_rating)
            if rating_form.is_valid():
                rating = rating_form.save(commit=False)
                rating.movie = movie
                rating.user = request.user
                rating.save()
                return redirect('movie_detail', pk=pk)
        else:
            rating_form = RatingForm(instance=user_rating)

    # 📊 Средняя оценка
    average_rating = movie.ratings.aggregate(avg=Avg('value'))['avg']

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'comments': comments,
        'form': comment_form,
        'rating_form': rating_form,
        'user_rating': user_rating,
        'average_rating': average_rating,
        'related_movies': related_movies,
    })

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    if comment.user == request.user:
        movie_id = comment.movie.id
        comment.delete()
        return redirect('movie_detail', pk=movie_id)

    return redirect('movie_detail', pk=comment.movie.id)


@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)

    if comment.user != request.user:
        return redirect('movie_detail', pk=comment.movie.id)

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect('movie_detail', pk=comment.movie.id)
    else:
        form = CommentForm(instance=comment)

    return render(request, 'movies/edit_comment.html', {
        'form': form,
        'comment': comment
    })
from django.http import JsonResponse

def ajax_movie_search(request):
    q = request.GET.get('term', '')
    movies = Movie.objects.filter(title__icontains=q)[:10]
    results = []
    for movie in movies:
        results.append({
            'label': f"{movie.title} ({movie.release_year})",
            'value': movie.title
        })
    return JsonResponse(results, safe=False)
