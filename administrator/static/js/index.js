import { requestPermission } from "./notifications.js"


function openModal(innerHTML) {
    const modalBackground = document.getElementsByClassName("modalBackground")[0];
    const modalClose = document.getElementsByClassName("modalClose")[0];
    const modalWindow = document.getElementsByClassName("modalWindow")[0];
    // делаем модальное окно видимым
    modalBackground.style.display = "block";
    modalWindow.innerHTML = innerHTML;
    // нажатие на крестик закрытия модального окна
    modalClose.addEventListener("click", function () {
        modalBackground.style.display = "none";
    });
    modalBackground.addEventListener("click", function (event) {
        if (event.target === modalBackground) {
            modalBackground.style.display = "none";
        }
    });
}


async function openModalToSaveRow(rowId) {
    console.log(`openModalToSaveRow ${rowId}`)
    const response = await fetch("./plea", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({"id": rowId})
    });

    if (response.ok) {
        openModal(await response.text())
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
        let pleaPage = document.getElementById("plea");
        pleaPage.innerHTML = await response.text();
        pleaPage.querySelectorAll(".single-plea").forEach(element => {
            let plea_id = element.getAttribute('data-plea-id');
            element.addEventListener("click", async function () {
                await openModalToSaveRow(plea_id)
            })
        })
    } else {
        console.log(await response.text());
    }
}


document.addEventListener("DOMContentLoaded",function () {
    document.getElementById("plea_btn").addEventListener("click", onPleaClick);
})
