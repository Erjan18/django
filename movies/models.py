from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator

class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Movie(models.Model):

    title = models.CharField(max_length=200)
    description = models.TextField()
    categories = models.ManyToManyField(Category, related_name='movies')
    release_year = models.IntegerField()
    image = models.ImageField(upload_to='movies/', blank=True, null=True)
    recommended = models.BooleanField(default=False)
    liked_by = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_movies', blank=True)
    video = models.FileField(
        upload_to='videos/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'mov', 'webm'])]
    )

    def __str__(self):
        return self.title


from django.utils import timezone

class Comment(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Комментарий от {self.user.username} к «{self.movie.title}»"


class Rating(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    value = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)])

    class Meta:
        unique_together = ('movie', 'user')  # Один пользователь — одна оценка

    def __str__(self):
        return f"{self.movie.title} - {self.value}⭐ от {self.user.username}"
