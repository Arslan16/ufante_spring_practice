import { requestPermission } from "./notifications.js"
import { marked } from "./markdown.js";


async function openNewsToRead(row_id) {
    const response = await fetch("read_news", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({"id": row_id})
    });
    if (response.ok) {
        const modalNews = document.getElementsByClassName("modalNews")[0];
        modalNews.innerHTML = await response.text();
        let markdownText = document.getElementById("news_content").innerText;
        document.getElementById("news_content").innerHTML = marked.parse(markdownText);
        const modalBackground = document.getElementsByClassName("modalBackground")[0];
        modalBackground.style.display = "block";
        const modalClose = document.querySelectorAll(".modalClose");
        modalClose.forEach(element => {
            element.addEventListener("click", function () {
                modalBackground.style.display = "none";
            })
        });
        modalBackground.addEventListener("click", function (event) {
            if (event.target === modalBackground) {
                modalBackground.style.display = "none";
            }
        });
    }
}

// Нажатие на кнопку "Новости" в панели навигации
export async function onNewsClick() {
    await requestPermission();
    const response = await fetch("/news", {
        method: "GET"
    });

    if (response.ok) {
        let newsPage = document.getElementById("placeholder");
        newsPage.innerHTML = await response.text();
        let createNewsBtn = document.getElementById("create_news_btn");
        if (createNewsBtn) {
            createNewsBtn.addEventListener("click", onCreateNewsClick)
        }
        newsPage.querySelectorAll(".single-news-item").forEach(element => {
            let news_id = element.getAttribute('data-news-id');
            element.addEventListener("click", async function () {
                await openNewsToRead(news_id);
            })
        })
    } else {
        console.log(await response.text());
    }
}