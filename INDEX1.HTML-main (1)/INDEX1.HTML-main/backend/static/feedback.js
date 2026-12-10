// ==================================
// Week 15：五星滿意度回饋系統
// ==================================

document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("feedback-form");

    if (!form) return;

    const button = document.getElementById("feedback-submit");
    const message = document.getElementById("feedback-message");

    const ratingInputs = form.querySelectorAll(
        'input[name="star_rating"]'
    );

    const ratingText = document.getElementById("rating-text");
    const commentInput = document.getElementById("feedback-comment");
    const feedbackCount = document.getElementById("feedback-count");

    let sending = false;

    // ==================================
    // 1. 滿意度評分文字
    // ==================================

    const ratingLabels = {
        1: "1 分－非常不滿意",
        2: "2 分－不滿意",
        3: "3 分－普通",
        4: "4 分－滿意",
        5: "5 分－非常滿意"
    };

    function updateRating() {

        const selected = form.querySelector(
            'input[name="star_rating"]:checked'
        );

        ratingText.textContent = selected
            ? ratingLabels[selected.value]
            : "請選擇滿意度";

    }

    ratingInputs.forEach(function (input) {

        input.addEventListener("change", function () {

            updateRating();
            message.textContent = "";

        });

    });

    // ==================================
    // 2. 即時字數統計
    // ==================================

    function updateCount() {

        feedbackCount.textContent =
            `${commentInput.value.length} / 2000`;

    }

    commentInput.addEventListener("input", function () {

        updateCount();
        message.textContent = "";

    });

    // ==================================
    // 3. 表單重設
    // ==================================

    form.addEventListener("reset", function () {

        ratingText.textContent = "請選擇滿意度";
        feedbackCount.textContent = "0 / 2000";

    });

    // 初始化畫面

    updateRating();
    updateCount();

    // ==================================
    // 4. 送出回饋資料
    // ==================================

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        if (sending || !form.reportValidity()) return;

        const rating = form.querySelector(
            'input[name="star_rating"]:checked'
        );

        const comment = commentInput.value.trim();

        // 驗證必填欄位

        if (!rating || !comment) {

            message.style.color = "#b91c1c";

            message.textContent =
                "請選擇滿意度並填寫意見。";

            return;

        }

        // 將星等轉換為整數

        const starRating = Number(rating.value);

        if (!Number.isInteger(starRating) ||
            starRating < 1 ||
            starRating > 5) {

            message.style.color = "#b91c1c";

            message.textContent =
                "請選擇 1～5 顆星。";

            return;

        }

        // 驗證意見長度

        if (comment.length > 2000) {

            message.style.color = "#b91c1c";

            message.textContent =
                "意見不可超過 2000 字。";

            return;

        }

        // 取得 CSRF Token

        const token = form.querySelector(
            '[name="csrfmiddlewaretoken"]'
        ).value;

        // 防止重複送出

        sending = true;
        button.disabled = true;
        button.textContent = "送出中…";
        message.textContent = "";

        try {

            // 傳送資料至 Django API

            const response = await fetch(form.dataset.apiUrl, {

                method: "POST",

                credentials: "same-origin",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": token
                },

                body: JSON.stringify({

                    page_id: form.dataset.pageId,
                    star_rating: starRating,
                    comment: comment

                })

            });

            // CSRF 驗證失敗

            if (response.status === 403) {

                throw new Error(
                    "驗證失敗，請重新整理頁面再試。"
                );

            }

            const result = await response.json();

            if (!response.ok || !result.success) {

                throw new Error(
                    result.message || "送出失敗，請稍後再試。"
                );

            }

            // 送出成功

            message.style.color = "#15803d";

            message.textContent =
                result.message + " 回饋編號：" + result.id;

            form.reset();

        } catch (error) {

            // 送出失敗

            message.style.color = "#b91c1c";

            message.textContent =
                "未能確認送出成功：" + error.message;

        } finally {

            sending = false;
            button.disabled = false;
            button.textContent = "送出回饋";

        }

    });

    console.log("Week 15 五星回饋系統已載入");

});