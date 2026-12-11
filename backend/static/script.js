

// ==========================================
// Week 15：學術論著搜尋、篩選與統計分析
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    const publicationList =
        document.getElementById("publicationList");

    // 其他頁面不執行這段程式
    if (!publicationList) return;

    const searchInput = document.getElementById("searchInput");
    const yearFilter = document.getElementById("yearFilter");
    const typeFilter = document.getElementById("typeFilter");
    const chartType = document.getElementById("chartType");

    const publicationCount =
        document.getElementById("publicationCount");

    const yearCount =
        document.getElementById("yearCount");

    const noResults =
        document.getElementById("noResults");

    // Week 15：新增介面元件
    const searchResultSummary =
        document.getElementById("searchResultSummary");

    const resetFilters =
        document.getElementById("resetFilters");

    const resetEmptyFilters =
        document.getElementById("resetEmptyFilters");

    const chartSummary =
        document.getElementById("publicationChartSummary");

    const publications = Array.from(
        publicationList.querySelectorAll(".publication")
    );

    let publicationChart = null;

// 套用篩選按鈕
const applyFilters =
    document.getElementById("applyFilters");

// 儲存已正式套用的篩選條件
let appliedFilters = {
    keyword: "",
    year: "all",
    type: "all"
};

    // 論文類型名稱
    const typeLabels = {
        journal: "期刊論文",
        conference: "研討會論文",
        other: "其他"
    };

    // ==================================
    // 1. 移除重複年份
    // ==================================

    const seenYears = new Set();

    Array.from(yearFilter.options).forEach(option => {

        if (option.value === "all") return;

        if (seenYears.has(option.value)) {
            option.remove();
        } else {
            seenYears.add(option.value);
        }

    });

    // ==================================
    // 2. 動態更新論文類型
    // ==================================

    function updateTypeOptions() {

        const selectedYear = yearFilter.value;
        const previousType = typeFilter.value;

        const availableTypes = new Set();

        publications.forEach(publication => {

            if (
                selectedYear === "all" ||
                publication.dataset.year === selectedYear
            ) {
                availableTypes.add(publication.dataset.type);
            }

        });

        typeFilter.innerHTML =
            '<option value="all">全部類型</option>';

        Object.keys(typeLabels).forEach(type => {

            if (availableTypes.has(type)) {

                const option = document.createElement("option");

                option.value = type;
                option.textContent = typeLabels[type];

                typeFilter.appendChild(option);

            }

        });

        // 保留仍然有效的篩選條件
        if (availableTypes.has(previousType)) {
            typeFilter.value = previousType;
        } else {
            typeFilter.value = "all";
        }

    }

    // ==================================
    // 3. 取得符合條件的論文
    // ==================================

function getFilteredPublications() {

    const keyword = appliedFilters.keyword;
    const selectedYear = appliedFilters.year;
    const selectedType = appliedFilters.type;

        return publications.filter(publication => {

            const title = publication.querySelector("h3")
                .textContent.toLowerCase();

            const authors = publication.querySelector(
                ".publication-authors"
            ).textContent.toLowerCase();

            const year = publication.dataset.year;
            const type = publication.dataset.type;

            const matchSearch =
                title.includes(keyword) ||
                authors.includes(keyword);

            const matchYear =
                selectedYear === "all" ||
                year === selectedYear;

            const matchType =
                selectedType === "all" ||
                type === selectedType;

            return matchSearch && matchYear && matchType;

        });

    }

    // ==================================
    // 4. 圖表數值標示
    // ==================================

    const valueLabelPlugin = {

        id: "publicationValueLabels",

        afterDatasetsDraw(chart) {

            const ctx = chart.ctx;

            ctx.save();

            ctx.font = "bold 13px sans-serif";
            ctx.fillStyle = "#17365d";
            ctx.textAlign = "center";
            ctx.textBaseline = "bottom";

            chart.data.datasets.forEach((dataset, index) => {

                const meta = chart.getDatasetMeta(index);

                if (!chart.isDatasetVisible(index)) return;

                meta.data.forEach((element, dataIndex) => {

                    const value = dataset.data[dataIndex];

                    ctx.fillText(
                        String(value),
                        element.x,
                        element.y - 8
                    );

                });

            });

            ctx.restore();

        }

    };

    // ==================================
    // 5. 更新統計圖表及文字摘要
    // ==================================

    function updateChart(filtered) {

        const yearlyCounts = {};

        filtered.forEach(publication => {

            const year = publication.dataset.year;

            yearlyCounts[year] =
                (yearlyCounts[year] || 0) + 1;

        });

        const years = Object.keys(yearlyCounts).sort();

        const counts = years.map(
            year => yearlyCounts[year]
        );

        // 更新圖表文字摘要
        if (chartSummary) {

            if (filtered.length === 0) {

                chartSummary.textContent =
                    "目前沒有符合條件的論文，無法產生年度統計。";

            } else {

                const details = years.map(year =>
                    `${year} 年：${yearlyCounts[year]} 篇`
                ).join("；");

                chartSummary.textContent =
                    `目前共 ${filtered.length} 篇論文，` +
                    `涵蓋 ${years.length} 個年份。` +
                    `各年度分布：${details}。`;

            }

        }

        const canvas =
            document.getElementById("publicationChart");

        if (!canvas || typeof Chart === "undefined") return;

        if (publicationChart) {
            publicationChart.destroy();
        }

        publicationChart = new Chart(canvas, {

            type: chartType.value,

            data: {

                labels: years,

                datasets: [{

                    label: "論文數量",
                    data: counts,

                    backgroundColor:
                        "rgba(23, 54, 93, 0.65)",

                    borderColor: "#17365d",
                    borderWidth: 2,

                    tension: 0.3,
                    fill: false,

                    pointRadius: 5,
                    pointHoverRadius: 7,

                    maxBarThickness: 65

                }]

            },

            plugins: [valueLabelPlugin],

            options: {

                responsive: true,
                maintainAspectRatio: false,

                layout: {
                    padding: {
                        top: 20
                    }
                },

                plugins: {

                    legend: {
                        display: false
                    }

                },

                scales: {

                    y: {

                        beginAtZero: true,
                        grace: "20%",

                        ticks: {
                            precision: 0
                        }

                    }

                }

            }

        });

    }

    // ==================================
    // 6. 即時更新搜尋結果及統計資訊
    // ==================================

    function updateDashboard() {

        const filtered = getFilteredPublications();

        publications.forEach(publication => {

            publication.hidden =
                !filtered.includes(publication);

        });

        publicationCount.textContent = filtered.length;

        const years = new Set(
            filtered.map(p => p.dataset.year)
        );

        yearCount.textContent = years.size;

        // 即時顯示搜尋結果
        if (searchResultSummary) {

            if (filtered.length === 0) {

                searchResultSummary.textContent =
                    "目前沒有符合條件的論文";

            } else {

                searchResultSummary.textContent =
                    `目前顯示 ${filtered.length} 筆論文` +
                    `（共 ${publications.length} 筆）`;

            }

        }

        // 查無結果提示
        noResults.hidden =
            filtered.length > 0 ||
            publications.length === 0;

        updateChart(filtered);

    }

    // ==================================
    // 7. 重設所有篩選條件
    // ==================================

    function resetAllFilters(targetId) {

    // 清除輸入欄位
    searchInput.value = "";
    yearFilter.value = "all";

    updateTypeOptions();

    typeFilter.value = "all";

    // 清除已套用的篩選條件
    appliedFilters = {
        keyword: "",
        year: "all",
        type: "all"
    };

    

    // 恢復全部資料
    updateDashboard();

    // 記錄重設篩選行為
    if (window.UITracker && UITracker.isEnabled()) {

        UITracker.track("filter_change", targetId, {

            selected_year: "all",
            selected_type: "all",
            result_count: publications.length,
            reason: "reset"

        });

    }

    searchInput.focus();

}

    } // resetAllFilters 結束

if (resetFilters) {
    resetFilters.addEventListener("click", () => {
        resetAllFilters("resetFilters");
    });
}

if (resetEmptyFilters) {
    resetEmptyFilters.addEventListener("click", () => {
        resetAllFilters("resetEmptyFilters");
    });
}

function showPendingFilters() {
    // 原本內容
}

// ==================================
// 8. 尚未套用篩選提示
// ==================================

function showPendingFilters() {

    const hasChanges =
        searchInput.value.trim().toLowerCase()
            !== appliedFilters.keyword ||
        yearFilter.value !== appliedFilters.year ||
        typeFilter.value !== appliedFilters.type;

    if (hasChanges && searchResultSummary) {

        searchResultSummary.textContent =
            `目前顯示 ${getFilteredPublications().length} 筆論文，` +
            "篩選條件已變更，請按下「套用篩選」。";

    } else {

        updateDashboard();

    }

}

// ==================================
// 9. 正式套用篩選條件
// ==================================

function applyAllFilters() {

    // 儲存使用者選擇的條件
    appliedFilters = {

        keyword: searchInput.value.trim().toLowerCase(),
        year: yearFilter.value,
        type: typeFilter.value

    };

    // 更新列表、統計數量及圖表
    updateDashboard();

    // 記錄正式套用篩選行為
    if (window.UITracker && UITracker.isEnabled()) {

        const filtered = getFilteredPublications();

        UITracker.track("filter_apply", "applyFilters", {

            keyword_length: searchInput.value.trim().length,
            selected_year: appliedFilters.year,
            selected_type: appliedFilters.type,
            result_count: filtered.length

        });

    }

}

// 點擊套用篩選按鈕
if (applyFilters) {

    applyFilters.addEventListener("click", function () {

        applyAllFilters();

    });

}

// 按下 Enter 執行搜尋
searchInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter" && !event.isComposing) {

        event.preventDefault();

        applyAllFilters();

    }

});

// ==================================
// 10. 搜尋及篩選條件變更
// ==================================

// 輸入關鍵字
searchInput.addEventListener("input", function () {

    showPendingFilters();

});

// 選擇年份
yearFilter.addEventListener("change", function () {

    // 動態更新可選擇的論文類型
    updateTypeOptions();

    showPendingFilters();

});

// 選擇論文類型
typeFilter.addEventListener("change", function () {

    showPendingFilters();

});


    // ==================================
    // 11. 圖表切換與行為追蹤
    // ==================================

   chartType.addEventListener("change", function () {

    updateChart(getFilteredPublications());
        if (window.UITracker && UITracker.isEnabled()) {

            UITracker.track("chart_change", "chartType", {

                selected_chart: chartType.value

            });

        }

    });

    // ==================================
    // 12. 初次載入
    // ==================================

    updateTypeOptions();

    updateDashboard();

});



/* ==================================
   Week 15：主持計畫互動功能改善
   ================================== */

document.addEventListener("DOMContentLoaded", function () {

    const projectList = document.getElementById("projectList");

    // 只有主持計畫頁面才執行
    if (!projectList) return;

    const searchInput = document.getElementById("projectSearch");
    const yearFilter = document.getElementById("projectYearFilter");
    const fundingFilter = document.getElementById("fundingFilter");
    const chartType = document.getElementById("projectChartType");

    const projectCount = document.getElementById("projectCount");
    const projectYearCount = document.getElementById("projectYearCount");
    const noResults = document.getElementById("projectNoResults");

    const resultSummary = document.getElementById("projectResultSummary");
    const chartSummary = document.getElementById("projectChartSummary");

    const applyButton = document.getElementById("applyProjectFilters");
    const resetButton = document.getElementById("resetProjectFilters");
    const resetEmptyButton = document.getElementById("resetEmptyProjectFilters");

    const projects = Array.from(
        projectList.querySelectorAll(".project")
    );

    let projectChart = null;

    // 儲存已正式套用的篩選條件
    let appliedFilters = {
        keyword: "",
        year: "all",
        funding: "all"
    };

    // 統一行為追蹤
    function trackEvent(eventType, targetId, data = {}) {
        if (window.UITracker && UITracker.isEnabled()) {
            UITracker.track(eventType, targetId, data);
        }
    }

    // 處理缺少補助單位的資料
    function getFunding(project) {
        return (project.dataset.funding || "").trim()
            || "__missing__";
    }

    // 依照年份動態更新補助單位選項
    function updateFundingOptions() {

        const selectedYear = yearFilter.value;
        const previousFunding = fundingFilter.value;

        const availableFunding = new Set();

        projects.forEach(project => {

            if (
                selectedYear === "all" ||
                project.dataset.year === selectedYear
            ) {
                availableFunding.add(getFunding(project));
            }
        });

        fundingFilter.innerHTML = "";

        fundingFilter.add(
            new Option("全部補助單位", "all")
        );

        Array.from(availableFunding)
            .filter(funding => funding !== "__missing__")
            .sort((a, b) => a.localeCompare(b, "zh-TW"))
            .forEach(funding => {
                fundingFilter.add(
                    new Option(funding, funding)
                );
            });

        if (availableFunding.has("__missing__")) {
            fundingFilter.add(
                new Option(
                    "補助單位未提供",
                    "__missing__"
                )
            );
        }

        // 保留仍然有效的選項
        if (availableFunding.has(previousFunding)) {
            fundingFilter.value = previousFunding;
        } else {
            fundingFilter.value = "all";
        }
    }

    // 取得符合已套用條件的主持計畫
    function getFilteredProjects() {

        const keyword = appliedFilters.keyword.toLowerCase();

        return projects.filter(project => {

            const title = project.querySelector("h3")
                .textContent.toLowerCase();

            const investigator = (
                project.querySelector(".publication-authors")
                    ?.textContent || ""
            ).toLowerCase();

            const year = project.dataset.year;
            const funding = getFunding(project);

            const matchSearch =
                title.includes(keyword) ||
                investigator.includes(keyword);

            const matchYear =
                appliedFilters.year === "all" ||
                year === appliedFilters.year;

            const matchFunding =
                appliedFilters.funding === "all" ||
                funding === appliedFilters.funding;

            return matchSearch && matchYear && matchFunding;
        });
    }

    // 圖表數值標示
    const valueLabelPlugin = {

        id: "projectValueLabels",

        afterDatasetsDraw(chart) {

            const ctx = chart.ctx;

            ctx.save();

            ctx.font = "bold 13px Arial";
            ctx.fillStyle = "#17365d";
            ctx.textAlign = "center";
            ctx.textBaseline = "bottom";

            chart.data.datasets.forEach((dataset, index) => {

                if (!chart.isDatasetVisible(index)) return;

                const meta = chart.getDatasetMeta(index);

                meta.data.forEach((element, i) => {

                    ctx.fillText(
                        dataset.data[i],
                        element.x,
                        element.y - 8
                    );

                });
            });

            ctx.restore();
        }
    };

    // 更新圖表及文字摘要
    function updateChart(filteredProjects) {

        const yearlyCounts = {};

        filteredProjects.forEach(project => {

            const year = project.dataset.year;

            yearlyCounts[year] =
                (yearlyCounts[year] || 0) + 1;
        });

        const years = Object.keys(yearlyCounts).sort();

        const counts = years.map(
            year => yearlyCounts[year]
        );

        // 更新圖表文字摘要
        if (filteredProjects.length === 0) {

            chartSummary.textContent =
                "目前沒有符合篩選條件的主持計畫。";

        } else {

            const yearDetails = years.map(
                year => `${year} 年 ${yearlyCounts[year]} 筆`
            ).join("、");

            chartSummary.textContent =
                `目前共 ${filteredProjects.length} 筆主持計畫，` +
                `涵蓋 ${years.length} 個開始年份。` +
                `各年度分布：${yearDetails}。`;
        }

        const canvas = document.getElementById("projectChart");

        if (!canvas || typeof Chart === "undefined") return;

        if (projectChart) {
            projectChart.destroy();
        }

        projectChart = new Chart(canvas, {

            type: chartType.value,

            data: {
                labels: years,

                datasets: [{
                    label: "主持計畫數量",
                    data: counts,
                    backgroundColor: "rgba(23, 54, 93, 0.65)",
                    borderColor: "#17365d",
                    borderWidth: 2,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    maxBarThickness: 65,
                    tension: 0.3,
                    fill: false
                }]
            },

            plugins: [valueLabelPlugin],

            options: {

                responsive: true,
                maintainAspectRatio: false,

                layout: {
                    padding: {
                        top: 20
                    }
                },

                plugins: {
                    legend: {
                        display: false
                    }
                },

                scales: {
                    y: {
                        beginAtZero: true,
                        grace: "20%",
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });
    }

    // 更新列表、統計卡片及圖表
    function updateDashboard() {

        const filteredProjects = getFilteredProjects();

        const visibleProjects = new Set(filteredProjects);

        projects.forEach(project => {
            project.hidden = !visibleProjects.has(project);
        });

        const visibleYears = new Set(
            filteredProjects.map(project => project.dataset.year)
        );

        projectCount.textContent = filteredProjects.length;

        projectYearCount.textContent = visibleYears.size;

        resultSummary.textContent =
            `目前顯示 ${filteredProjects.length} 筆計畫`;

        noResults.hidden =
            filteredProjects.length > 0 ||
            projects.length === 0;

        updateChart(filteredProjects);

        return filteredProjects.length;
    }

    // 提示使用者尚未套用新的篩選條件
    function showPendingFilters() {

        const hasChanges =
            searchInput.value.trim() !== appliedFilters.keyword ||
            yearFilter.value !== appliedFilters.year ||
            fundingFilter.value !== appliedFilters.funding;

        const resultCount = getFilteredProjects().length;

        if (hasChanges) {

            resultSummary.textContent =
                `目前顯示 ${resultCount} 筆計畫，` +
                `篩選條件已變更，請按下「套用篩選」。`;

        } else {

            resultSummary.textContent =
                `目前顯示 ${resultCount} 筆計畫`;
        }
    }

    // 正式套用篩選
    function applyAllFilters() {

        appliedFilters = {
            keyword: searchInput.value.trim(),
            year: yearFilter.value,
            funding: fundingFilter.value
        };

        const resultCount = updateDashboard();

        // 列表回到最上方
        projectList.scrollTop = 0;

        // 記錄正式查詢行為
        trackEvent("filter_apply", "applyProjectFilters", {

            keyword_length: appliedFilters.keyword.length,

            selected_year: appliedFilters.year,

            selected_funding: appliedFilters.funding,

            result_count: resultCount
        });
    }

    // 重設全部篩選條件
    function resetAllFilters(targetId) {

        searchInput.value = "";
        yearFilter.value = "all";

        updateFundingOptions();

        fundingFilter.value = "all";

        appliedFilters = {
            keyword: "",
            year: "all",
            funding: "all"
        };

        const resultCount = updateDashboard();

        projectList.scrollTop = 0;

        trackEvent("filter_change", targetId, {

            selected_year: "all",
            selected_funding: "all",
            result_count: resultCount,
            reason: "reset"
        });

        searchInput.focus();
    }

    // 搜尋欄位
    searchInput.addEventListener("input", showPendingFilters);

    // 支援 Enter 鍵套用篩選
    searchInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter" && !event.isComposing) {

            event.preventDefault();

            applyAllFilters();
        }
    });

    // 年份選擇
    yearFilter.addEventListener("change", function () {

        updateFundingOptions();

        showPendingFilters();
    });

    // 補助單位選擇
    fundingFilter.addEventListener(
        "change",
        showPendingFilters
    );

    // 套用篩選按鈕
    applyButton.addEventListener("click", applyAllFilters);

    // 重設篩選按鈕
    resetButton.addEventListener("click", function () {

        resetAllFilters("resetProjectFilters");
    });

    // 查無結果時的重設按鈕
    resetEmptyButton.addEventListener("click", function () {

        resetAllFilters("resetEmptyProjectFilters");
    });

    // 切換圖表類型
    chartType.addEventListener("change", function () {

        updateChart(getFilteredProjects());

        trackEvent("chart_change", "projectChartType", {

            selected_chart: chartType.value
        });
    });

    // 記錄計畫詳細資料的展開與收合
    projectList.querySelectorAll(".project-details")
        .forEach(details => {

            details.addEventListener("toggle", function () {

                trackEvent("detail_toggle", "projectDetails", {

                    reason: details.open ? "open" : "close"
                });
            });
        });

    // 網頁載入時顯示全部主持計畫
    updateFundingOptions();

    updateDashboard();
});
