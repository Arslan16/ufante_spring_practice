import { requestPermission } from "./notifications.js"
import { onNewsClick } from "./news.js"
import { modalSaveOnClick } from "./modal.js"


async function openModalToSaveRow(rowId, url) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({"id": rowId})
    });

    if (response.ok) {
        const modalContentPlaceholder = document.getElementById("modalContentPlaceholder");
        modalContentPlaceholder.innerHTML = await response.text();
        const modalBackground = document.querySelector(".modalBackground");
        modalBackground.style.display = "block";
        const modalNews = document.querySelector(".modalNews");
        modalNews.style.display = "none"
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
        document.getElementById("save_plea_btn").onclick = modalSaveOnClick
    } else {
        console.log(response.text());
    }
};


// Нажатие на кнопку "Заявки" в панели навигации
async function onPleaClick() {
    await requestPermission();
    const response = await fetch("/plea", {
        method: "GET"
    });

    if (response.ok) {
        let pleaPage = document.getElementById("placeholder");
        pleaPage.innerHTML = await response.text();
        pleaPage.querySelectorAll(".single-plea").forEach(element => {
            let plea_id = element.getAttribute('data-plea-id');
            element.addEventListener("click", async function () {
                await openModalToSaveRow(plea_id, "/plea")
            })
        })
    } else {
        console.log(await response.text());
    }
}


document.addEventListener("DOMContentLoaded",function () {
    document.getElementById("plea_btn").addEventListener("click", onPleaClick);
    document.getElementById("news_btn").addEventListener("click", onNewsClick);
})
