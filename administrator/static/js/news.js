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


// Нажатие на кнопку "Удалить" в модальном окне чтения новости
async function deleteNews(row_id) {
    const response = await fetch("/delete_news", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: row_id})
    });
    if (! response.ok) return;
    document.querySelector(".modalBackground").style.display = "none";
    let el = document.querySelector(`.single-news-item[data-news-id="${row_id}"]`);
    if (el) el.remove();
}


async function updateNews(row_id) {
    let data = {
        "id": row_id,
        "title": document.getElementById("title").value,
        "preview": document.getElementById("preview").value,
        "text": document.getElementById("content").value
    };

    let allValid = Object.entries(data)
        .filter(([key]) => key !== "id")
        .every(([_, value]) => value.trim().length > 5);

    if (!allValid) {
        document.getElementById("editor_notification_label").innerText = "Все поля должны содержать больше 5 символов!";
        return;
    }

    const response = await fetch("/update_news", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data)
    });
    if (response.ok) {
        await onNewsClick();
    }
}


async function onUpdateNewsClick (row_id) {
    const response = await fetch("/news_editor", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: row_id})
    });
    if (response.ok) {
        document.querySelector(".modalBackground").style.display = "none";
        let newsPage = document.getElementById("placeholder");
        newsPage.innerHTML = await response.text();
        let save_news_btn = document.getElementById("save_news_btn");
        save_news_btn.onclick = async function () {
            await updateNews(row_id);
        };
    } else {
        console.log(await response.text())
    }
}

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
        const deleteBtn = document.getElementById("delete_news_btn");
        if (deleteBtn) {
            deleteBtn.onclick = async function () {
                await deleteNews(row_id);
            };
        };
        const updateBtn = document.getElementById("edit_news_btn");
        if (updateBtn) {
            updateBtn.onclick = async function () {
                await onUpdateNewsClick(row_id);
            };
        };
        document.querySelector(".modalBackground").style.display = "block";
    };
}

// Нажатие на сохранить в редакторе новости
async function createNews() {
    let data = {
        "title": document.getElementById("title").value,
        "preview": document.getElementById("preview").value,
        "text": document.getElementById("content").value
    }
    let allValid = Object.entries(data)
        .filter(([key]) => key !== "id")
        .every(([_, value]) => value.trim().length > 5);

    if (!allValid) {
        document.getElementById("editor_notification_label").innerText = "Все поля должны содержать больше 5 символов!";
        return;
    }
    const response = await fetch("/create_news", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data)
    });
    if (response.ok) {
        await onNewsClick();
    }
}


// Нажатие на кнопку "Создать новость"
async function onCreateNewsClick () {
    const response = await fetch("/news_editor", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({})
    });
    if (response.ok) {
        let newsPage = document.getElementById("placeholder");
        newsPage.innerHTML = await response.text();
        let save_news_btn = document.getElementById("save_news_btn");
        save_news_btn.onclick = createNews;
    } else {
        console.log(await response.text())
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
