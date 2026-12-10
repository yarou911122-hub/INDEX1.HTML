from django.db import models


# 學術論著
class Publication(models.Model):
    TYPE_CHOICES = [
        ("journal", "期刊論文"),
        ("conference", "研討會論文"),
        ("other", "其他"),
    ]

    title = models.CharField("論文標題", max_length=300)
    authors = models.CharField("作者", max_length=300)
    year = models.PositiveIntegerField("發表年份")

    publication_type = models.CharField(
        "論文類型",
        max_length=20,
        choices=TYPE_CHOICES
    )

    venue = models.CharField(
        "發表期刊或會議名稱",
        max_length=300,
        blank=True
    )

    url = models.URLField("論文連結", blank=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "學術論著"
        verbose_name_plural = "學術論著"
        ordering = ["-year", "-id"]


# 主持計畫
class Project(models.Model):

    title = models.CharField("計畫名稱", max_length=300)

    principal_investigator = models.CharField(
        "計畫主持人",
        max_length=100
    )

    start_year = models.PositiveIntegerField("開始年份")
    end_year = models.PositiveIntegerField("結束年份")

    funding_agency = models.CharField(
        "補助單位",
        max_length=200,
        blank=True
    )

    description = models.TextField(
        "計畫說明",
        blank=True
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "主持計畫"
        verbose_name_plural = "主持計畫"
        ordering = ["-start_year", "-id"]


# Week 11：網站操作紀錄資料模型
class UIEvent(models.Model):

    event_id = models.CharField(
        max_length=100,
        unique=True
    )

    session_id = models.CharField(max_length=100)
    seq = models.IntegerField()

    event_type = models.CharField(max_length=100)
    page_id = models.CharField(max_length=100)
    target_id = models.CharField(
        max_length=100,
        blank=True
    )

    occurred_at = models.DateTimeField()

    ui_version = models.CharField(
        max_length=50,
        blank=True
    )

    test_phase = models.CharField(
        max_length=50,
        blank=True
    )

    data = models.JSONField(
        default=dict,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.event_type} - {self.page_id}"


# Week 15：網站五星滿意度回饋
class Feedback(models.Model):

    # 保留 V1 舊版評價
    RATING_CHOICES = [
        ("like", "按讚"),
        ("dislike", "倒讚"),
    ]

    # 新增 V2 五星評分
    STAR_CHOICES = [
        (1, "非常不滿意"),
        (2, "不滿意"),
        (3, "普通"),
        (4, "滿意"),
        (5, "非常滿意"),
    ]

    page_id = models.CharField(
        "頁面識別碼",
        max_length=100
    )

    # 舊版評價欄位：允許空值
    rating = models.CharField(
        "舊版頁面評價",
        max_length=10,
        choices=RATING_CHOICES,
        blank=True,
        null=True
    )

    # 新增五星評分欄位
    star_rating = models.PositiveSmallIntegerField(
        "滿意度評分",
        choices=STAR_CHOICES,
        blank=True,
        null=True
    )

    comment = models.TextField(
        "意見內容",
        max_length=2000
    )

    created_at = models.DateTimeField(
        "送出時間",
        auto_now_add=True
    )

    # 顯示新舊版本評價
    def __str__(self):

        if self.star_rating is not None:
            return (
                f"{self.page_id} - "
                f"{self.star_rating} 星"
            )

        return (
            f"{self.page_id} - "
            f"{self.get_rating_display()}"
        )

    # 資料庫評分限制
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(star_rating__isnull=True)
                    |
                    models.Q(
                        star_rating__gte=1,
                        star_rating__lte=5
                    )
                ),
                name="feedback_valid_star_rating"
            )
        ]