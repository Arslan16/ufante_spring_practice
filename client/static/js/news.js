import { requestPermission } from "./notifications.js"
import { marked } from "./markdown.js";


function closeModal(event) {
    if (event.target === event.currentTarget) {
        event.currentTarget.style.display = "none";
    }
}

document.querySelectorAll(".modalBackground, .modalClose").forEach(
    el => el.onclick = closeModal
);

// Нажатие на новость
async function openNewsToRead(row_id) {
    const response = await fetch("/read_news", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: row_id})
    });

    if (!response.ok) return;
    document.querySelector(".modalNews").innerHTML = await response.text();
    let newsContent = document.getElementById("news_content");
    if (newsContent) {
        newsContent.innerHTML = marked.parse(newsContent.innerText);
        document.querySelector(".modalBackground").style.display = "block";
    };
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
        if (createNewsBtn) createNewsBtn.onclick = onCreateNewsClick
        newsPage.querySelectorAll(".single-news-item").forEach(element => {
            let news_id = Number(element.getAttribute('data-news-id'));
            element.onclick = async function () {
                await openNewsToRead(news_id)
            };
        });
    } else {
        console.log(await response.text());
    }
}
