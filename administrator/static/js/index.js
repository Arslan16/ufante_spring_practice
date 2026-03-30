import { requestPermission } from "./notifications.js"
import { onNewsClick } from "./news.js"


async function openModalToSaveRow(rowId, url) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({"id": rowId})
    });

    if (response.ok) {
        const modalWindow = document.getElementsByClassName("modalWindow")[0];
        modalWindow.innerHTML = await response.text();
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
