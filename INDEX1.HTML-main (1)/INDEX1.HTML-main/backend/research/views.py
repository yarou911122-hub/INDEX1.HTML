import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render
from .models import Publication, Project, UIEvent
from .models import Feedback
from django.db.models import Count, Avg, Q
import math
from django.db.models.functions import TruncDate


# 首頁
def home(request):
    return render(request, "index.html")


# 學術論著
def publication_list(request):
    publications = Publication.objects.all()

    return render(
        request,
        "publications.html",
        {"publications": publications}
    )


# 主持計畫
def project_list(request):
    projects = Project.objects.all()
    

    print("主持計畫數量：", projects.count())

    return render(
        request,
        "projects.html",
        {"projects": projects}
    )



# Week 11：接收網站操作紀錄

@require_POST
@csrf_protect
def receive_event(request):
    try:
        event = json.loads(request.body)

        if not isinstance(event, dict):
            return JsonResponse({
                "success": False,
                "message": "資料格式錯誤"
            }, status=400)

        # 檢查必要欄位
        required_fields = [
            "event_id",
            "session_id",
            "seq",
            "event_type",
            "page_id",
            "occurred_at"
        ]

        if any(event.get(field) is None for field in required_fields):
            return JsonResponse({
                "success": False,
                "message": "缺少必要欄位"
            }, status=400)

        # 將操作紀錄寫入資料庫
        record = UIEvent.objects.create(
            event_id=event["event_id"],
            session_id=event["session_id"],
            seq=event["seq"],
            event_type=event["event_type"],
            page_id=event["page_id"],
            target_id=event.get("target_id") or "",
            occurred_at=event["occurred_at"],
            ui_version=event.get("ui_version") or "",
            test_phase=event.get("test_phase") or "",
            data=event.get("data") or {}
        )

        return JsonResponse({
            "success": True,
            "message": "操作紀錄已儲存",
            "id": record.id
        })

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            "success": False,
            "message": "JSON 格式錯誤"
        }, status=400)



# 接收按讚、倒讚與意見回饋
# Week 15：接收五星滿意度回饋
@require_POST
@csrf_protect
def receive_feedback(request):

    # 1. 解析 JSON 資料
    try:
        data = json.loads(request.body)

    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({
            "success": False,
            "message": "JSON 格式錯誤"
        }, status=400)

    # 2. 驗證資料格式
    if not isinstance(data, dict):
        return JsonResponse({
            "success": False,
            "message": "資料格式錯誤"
        }, status=400)

    # 3. 取得前端傳送的資料
    page_id = data.get("page_id")
    star_rating = data.get("star_rating")
    comment = data.get("comment")

    # 4. 驗證頁面識別碼
    if page_id not in ("home", "publications", "projects"):
        return JsonResponse({
            "success": False,
            "message": "頁面識別碼錯誤"
        }, status=400)

    # 5. 驗證五星評分
    if type(star_rating) is not int or not 1 <= star_rating <= 5:
        return JsonResponse({
            "success": False,
            "message": "請選擇 1～5 顆星"
        }, status=400)

    # 6. 驗證意見內容
    if not isinstance(comment, str) or not comment.strip():
        return JsonResponse({
            "success": False,
            "message": "請填寫意見"
        }, status=400)

    # 7. 驗證意見長度
    if len(comment.strip()) > 2000:
        return JsonResponse({
            "success": False,
            "message": "意見不可超過 2000 字"
        }, status=400)

    # 8. 儲存至 Neon 資料庫
    record = Feedback.objects.create(
        page_id=page_id,
        star_rating=star_rating,
        comment=comment.strip()
    )

    # 9. 回傳成功訊息
    return JsonResponse({
        "success": True,
        "message": "感謝你的回饋，意見已儲存！",
        "id": record.id
    })



# ==========================================
# Week 15：使用者行為分析 Dashboard
# ==========================================

from django.contrib.admin.views.decorators import staff_member_required


@staff_member_required
def dashboard(request):

   # ======================================
# 1. 原始部署資料分析範圍
# ======================================

    events = UIEvent.objects.filter(id__lte=787)

    # ======================================
    # 2. 基本統計資料
    # ======================================

    total_events = events.count()

    total_sessions = (
        events
        .values("session_id")
        .distinct()
        .count()
    )

    total_page_views = events.filter(
        event_type="page_view"
    ).count()

    average_events_per_session = (
        round(total_events / total_sessions, 1)
        if total_sessions > 0 else 0
    )

    page_names = {
        "home": "首頁",
        "publications": "學術論著",
        "projects": "主持計畫",
    }

    event_names = {
        "page_view": "頁面瀏覽",
        "page_duration": "頁面可見時間",
        "nav_click": "導覽點擊",
        "search": "即時搜尋",
        "filter_change": "篩選變更或重設",
        "filter_apply": "套用篩選",
        "chart_change": "圖表切換",
        "detail_toggle": "詳細資料展開／收合",
        "form_invalid": "表單驗證失敗",
        "form_validated": "表單驗證成功",
    }


   

    # ======================================
    # 4. 每日操作趨勢
    # ======================================

    daily_events = (
        events
        .annotate(day=TruncDate("occurred_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )

    chart_labels = [
        item["day"].strftime("%Y-%m-%d")
        for item in daily_events
    ]

    chart_values = [
        item["count"]
        for item in daily_events
    ]


    # ======================================
    # 5. 各種操作事件統計
    # ======================================

    event_counts = (
        events
        .values("event_type")
        .annotate(count=Count("id"))
        .order_by("-count", "event_type")
    )

    event_labels = [
        item["event_type"]
        for item in event_counts
    ]

    event_display_labels = [
        event_names.get(
            item["event_type"],
            item["event_type"]
        )
        for item in event_counts
    ]

    event_values = [
        item["count"]
        for item in event_counts
    ]


    # ======================================
    # 6. 各頁面操作次數
    # ======================================

    page_counts = (
        events
        .values("page_id")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    page_labels = [
        page_names.get(
            item["page_id"],
            item["page_id"]
        )
        for item in page_counts
    ]

    page_values = [
        item["count"]
        for item in page_counts
    ]


    # ======================================
    # 7. 各頁面瀏覽次數
    # ======================================

    page_view_counts = (
        events
        .filter(event_type="page_view")
        .values("page_id")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    page_view_labels = [
        page_names.get(
            item["page_id"],
            item["page_id"]
        )
        for item in page_view_counts
    ]

    page_view_values = [
        item["count"]
        for item in page_view_counts
    ]


    # ======================================
    # 8. 各頁面平均可見時間片段
    # ======================================

    duration_events = events.filter(
        event_type="page_duration"
    ).values("page_id", "data")

    duration_totals = {}
    duration_counts = {}

    for event in duration_events:

        page_id = event["page_id"]
        data = event["data"]

        if not isinstance(data, dict):
            continue

        visible_ms = data.get("visible_ms")

        if (
            isinstance(visible_ms, (int, float))
            and not isinstance(visible_ms, bool)
            and math.isfinite(visible_ms)
            and visible_ms >= 0
        ):

            duration_totals[page_id] = (
                duration_totals.get(page_id, 0)
                + visible_ms
            )

            duration_counts[page_id] = (
                duration_counts.get(page_id, 0) + 1
            )

    duration_labels = []
    duration_values = []
    duration_sample_counts = []

    for page_id in sorted(duration_totals):

        total_ms = duration_totals[page_id]

        average_seconds = (
            total_ms
            / duration_counts[page_id]
            / 1000
        )

        duration_labels.append(
            page_names.get(page_id, page_id)
        )

        duration_values.append(
            round(average_seconds, 1)
        )

        duration_sample_counts.append(
            duration_counts[page_id]
        )


    # ======================================
    # 9. 搜尋與篩選行為分析
    # ======================================

    query_events = events.filter(
        event_type__in=["search", "filter_apply"]
    ).values(
        "page_id",
        "event_type",
        "data"
    )

    query_stats = {
        "search": {
            "total": 0,
            "success": 0,
            "zero": 0,
            "invalid": 0
        },
        "filter_apply": {
            "total": 0,
            "success": 0,
            "zero": 0,
            "invalid": 0
        }
    }

    query_page_stats = {}

    for event in query_events:

        data = event["data"]
        page_id = event["page_id"]
        event_type = event["event_type"]

        stats = query_stats[event_type]

        if not isinstance(data, dict):
            stats["invalid"] += 1
            continue

        result_count = data.get("result_count")

        # 排除無效或缺少結果數量的紀錄
        if (
            type(result_count) is not int
            or result_count < 0
        ):
            stats["invalid"] += 1
            continue

        if page_id not in query_page_stats:

            query_page_stats[page_id] = {
                "total": 0,
                "success": 0,
                "zero": 0
            }

        stats["total"] += 1

        query_page_stats[page_id]["total"] += 1

        if result_count > 0:

            stats["success"] += 1

            query_page_stats[page_id]["success"] += 1

        else:

            stats["zero"] += 1

            query_page_stats[page_id]["zero"] += 1

    # 分開計算舊版搜尋及新版套用篩選
    for stats in query_stats.values():

        stats["success_rate"] = (
            round(
                stats["success"] / stats["total"] * 100,
                1
            )
            if stats["total"] > 0 else None
        )

    total_queries = sum(
        stats["total"]
        for stats in query_stats.values()
    )

    successful_queries = sum(
        stats["success"]
        for stats in query_stats.values()
    )

    zero_result_queries = sum(
        stats["zero"]
        for stats in query_stats.values()
    )

    invalid_query_count = sum(
        stats["invalid"]
        for stats in query_stats.values()
    )

    # 不混合兩種不同的查詢紀錄方式
    if (
        query_stats["search"]["total"] > 0
        and query_stats["filter_apply"]["total"] > 0
    ):

        query_success_rate = None

    else:

        query_success_rate = (
            round(
                successful_queries / total_queries * 100,
                1
            )
            if total_queries > 0 else None
        )

    query_page_labels = []
    query_success_values = []
    query_zero_values = []

    for page_id, stats in query_page_stats.items():

        query_page_labels.append(
            page_names.get(page_id, page_id)
        )

        query_success_values.append(
            stats["success"]
        )

        query_zero_values.append(
            stats["zero"]
        )


    # ======================================
    # 10. 重設、圖表與詳細資料互動
    # ======================================

    total_resets = events.filter(
        event_type="filter_change",
        data__reason="reset"
    ).count()

    total_chart_changes = events.filter(
        event_type="chart_change"
    ).count()

    detail_open_count = events.filter(
        event_type="detail_toggle",
        data__reason="open"
    ).count()

    detail_close_count = events.filter(
        event_type="detail_toggle",
        data__reason="close"
    ).count()


    # ======================================
    # 11. 舊版按讚與倒讚統計
    # ======================================

    # Feedback 尚無版本與測試階段欄位，
    # 因此回饋資料獨立統計，不套用事件篩選。

    legacy_feedback = Feedback.objects.filter(
        star_rating__isnull=True,
        rating__in=["like", "dislike"]
    )

    total_likes = legacy_feedback.filter(
        rating="like"
    ).count()

    total_dislikes = legacy_feedback.filter(
        rating="dislike"
    ).count()

    total_legacy_feedback = (
        total_likes + total_dislikes
    )

    like_rate = (
        round(
            total_likes / total_legacy_feedback * 100,
            1
        )
        if total_legacy_feedback > 0 else None
    )

    feedback_counts = (
        legacy_feedback
        .values("page_id", "rating")
        .annotate(count=Count("id"))
    )

    feedback_pages = [
        "home",
        "publications",
        "projects"
    ]

    feedback_labels = [
        page_names[page]
        for page in feedback_pages
    ]

    feedback_likes = []
    feedback_dislikes = []

    for page in feedback_pages:

        likes = 0
        dislikes = 0

        for item in feedback_counts:

            if item["page_id"] == page:

                if item["rating"] == "like":
                    likes = item["count"]

                elif item["rating"] == "dislike":
                    dislikes = item["count"]

        feedback_likes.append(likes)
        feedback_dislikes.append(dislikes)


    # ======================================
    # 12. 新版五星評價統計
    # ======================================

    star_feedback = Feedback.objects.filter(
        star_rating__gte=1,
        star_rating__lte=5
    )

    total_star_feedback = star_feedback.count()

    average_rating = star_feedback.aggregate(
        average=Avg("star_rating")
    )["average"]

    if average_rating is not None:

        average_rating = round(
            float(average_rating),
            2
        )

    star_counts = {
        item["star_rating"]: item["count"]

        for item in (
            star_feedback
            .values("star_rating")
            .annotate(count=Count("id"))
        )
    }

    star_labels = [
        "5 星",
        "4 星",
        "3 星",
        "2 星",
        "1 星"
    ]

    star_values = [
        star_counts.get(star, 0)
        for star in [5, 4, 3, 2, 1]
    ]

    high_rating_count = star_feedback.filter(
        star_rating__gte=4
    ).count()

    low_rating_count = star_feedback.filter(
        star_rating__lte=2
    ).count()

    high_rating_rate = (
        round(
            high_rating_count
            / total_star_feedback * 100,
            1
        )
        if total_star_feedback > 0 else None
    )

    total_feedback = legacy_feedback.count()


    # ======================================
    # 13. 最近使用者文字回饋
    # ======================================

    recent_feedback = []

    feedback_records = (
    legacy_feedback
    .order_by("-created_at", "-id")
    )

    for record in feedback_records:

        if record.star_rating is not None:

            rating_display = (
                f"{record.star_rating} / 5 星"
            )

            rating_scheme = "五星評價"

        elif record.rating == "like":

            rating_display = "按讚"
            rating_scheme = "舊版評價"

        elif record.rating == "dislike":

            rating_display = "倒讚"
            rating_scheme = "舊版評價"

        else:

            rating_display = "未標記"
            rating_scheme = "未標記"

        recent_feedback.append({

            "id": record.id,

            "page": page_names.get(
                record.page_id,
                record.page_id
            ),

            "rating": rating_display,

            "rating_scheme": rating_scheme,

            "comment": record.comment,

            "created_at": record.created_at
        })


       # ======================================
    # 14. UI/UX 規則式自動分析
    # ======================================

    analysis_results = []

    # 1. 頁面瀏覽與導覽分析
    if page_view_values:

        max_index = page_view_values.index(
            max(page_view_values)
        )

        analysis_results.append({
            "title": "頁面瀏覽與導覽分析",
            "description": (
                f"{page_view_labels[max_index]}的瀏覽事件最多，"
                f"共 {page_view_values[max_index]} 次。"
                "建議維持清楚且一致的導覽配置，"
                "減少重複的功能入口，"
                "讓使用者能快速找到需要的資訊。"
            )
        })

    # 2. 頁面可見時間分析
    if duration_values:

        max_index = duration_values.index(
            max(duration_values)
        )

        analysis_results.append({
            "title": "頁面可見時間與資訊呈現",
            "description": (
                f"{duration_labels[max_index]}"
                "的平均可見時間片段最長，"
                f"約 {duration_values[max_index]} 秒，"
                f"共有 {duration_sample_counts[max_index]} 筆有效紀錄。"
                "較長的可見時間可能來自閱讀需求或操作負擔，"
                "建議搭配文字回饋檢視資訊層級、"
                "搜尋功能與詳細資料的呈現方式。"
            )
        })

    # 3. 搜尋行為分析
    search_stats = query_stats["search"]

    if search_stats["total"] > 0:

        zero_rate = round(
            search_stats["zero"]
            / search_stats["total"] * 100,
            1
        )

        analysis_results.append({
            "title": "搜尋結果與操作回饋",
            "description": (
                f"共記錄 {search_stats['total']} 次有效查詢，"
                f"其中 {search_stats['success']} 次有結果，"
                f"{search_stats['zero']} 次沒有結果。"
                f"零筆結果比例為 {zero_rate}%。"
                "建議提供即時結果數量、無結果提示、"
                "清除篩選條件及明確的套用按鈕。"
                "零筆結果不一定代表搜尋功能異常。"
            )
        })

    # 4. 圖表互動分析
    if total_chart_changes > 0:

        analysis_results.append({
            "title": "圖表互動與資訊視覺化",
            "description": (
                f"共記錄 {total_chart_changes} 次圖表切換事件。"
                "建議保留圖表切換功能，"
                "並提供清楚的數值標示、圖表說明"
                "及可閱讀的文字資料，"
                "提升資訊理解與介面可及性。"
            )
        })

    # 5. 舊版使用者滿意度分析
    if total_legacy_feedback > 0:

        analysis_results.append({
            "title": "舊版使用者滿意度",
            "description": (
                f"共收到 {total_legacy_feedback} 筆回饋，"
                f"其中按讚 {total_likes} 筆，"
                f"倒讚 {total_dislikes} 筆，"
                f"按讚率為 {like_rate}%。"
                "建議保留原有介面的優點，"
                "並透過文字意見找出具體的改善需求。"
            )
        })

    # 6. 新版五星評價分析
    if total_star_feedback > 0:

        analysis_results.append({
            "title": "新版五星滿意度",
            "description": (
                f"目前共收到 {total_star_feedback} 筆五星評價，"
                f"平均評分為 {average_rating} 星，"
                f"四星以上共 {high_rating_count} 筆。"
                "五星評價能提供更細緻的滿意度資訊。"
                "目前資料可能包含功能測試紀錄，"
                "不宜直接與舊版按讚率比較。"
            )
        })

    # 7. 使用者文字回饋
    if total_feedback > 0:

        analysis_results.append({
            "title": "使用者意見與改善需求",
            "description": (
                f"目前文字回饋統計範圍包含 {total_feedback} 筆回饋。"
                "建議人工閱讀意見內容，"
                "依照導覽配置、搜尋與篩選、"
                "資訊呈現、操作回饋及介面可及性進行分類，"
                "作為介面改善的依據。"
            )
        })

    # 8. 後續成效驗證
    analysis_results.append({
        "title": "介面改善與後續成效驗證",
        "description": (
            "新版介面完成後，應安排相同的操作任務，"
            "重新蒐集任務完成率、操作時間、"
            "操作錯誤及使用者滿意度。"
            "在測試條件與統計方式一致的情況下，"
            "才能進一步評估介面改善成效。"
        )
    })


    # ======================================
    # 15. 傳送資料至 Dashboard HTML
    # ======================================

    context = {

     

        # 基本統計
        "total_events": total_events,
        "total_sessions": total_sessions,
        "total_page_views": total_page_views,
        "average_events_per_session":
            average_events_per_session,

    
        # 每日操作趨勢
        "chart_labels": chart_labels,
        "chart_values": chart_values,

        # 操作類型
        "event_labels": event_labels,
        "event_display_labels": event_display_labels,
        "event_values": event_values,

        # 頁面操作
        "page_labels": page_labels,
        "page_values": page_values,

        # 頁面瀏覽
        "page_view_labels": page_view_labels,
        "page_view_values": page_view_values,

        # 頁面可見時間
        "duration_labels": duration_labels,
        "duration_values": duration_values,
        "duration_sample_counts":
            duration_sample_counts,

        # 搜尋與篩選
        "total_queries": total_queries,
        "successful_queries": successful_queries,
        "zero_result_queries": zero_result_queries,
        "invalid_query_count": invalid_query_count,
        "query_success_rate": query_success_rate,
        "query_stats": query_stats,
        "query_page_labels": query_page_labels,
        "query_success_values": query_success_values,
        "query_zero_values": query_zero_values,

        # 其他操作
        "total_resets": total_resets,
        "total_chart_changes": total_chart_changes,
        "detail_open_count": detail_open_count,
        "detail_close_count": detail_close_count,

        # 舊版評價
        "total_likes": total_likes,
        "total_dislikes": total_dislikes,
        "total_legacy_feedback": total_legacy_feedback,
        "like_rate": like_rate,
        "feedback_labels": feedback_labels,
        "feedback_likes": feedback_likes,
        "feedback_dislikes": feedback_dislikes,

        # 新版五星評價
        "total_star_feedback": total_star_feedback,
        "average_rating": average_rating,
        "star_labels": star_labels,
        "star_values": star_values,
        "high_rating_count": high_rating_count,
        "low_rating_count": low_rating_count,
        "high_rating_rate": high_rating_rate,

        # 文字回饋
        "total_feedback": total_feedback,
        "recent_feedback": recent_feedback,

        # 自動分析結果
        "analysis_results": analysis_results,
    }

    return render(
        request,
        "dashboard.html",
        context
    )
