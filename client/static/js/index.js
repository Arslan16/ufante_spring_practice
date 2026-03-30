import { requestPermission } from "./notifications.js"
import { onNewsClick } from "./news.js"

async function createPleaClick() {
    let newPleaWorkZone = document.getElementById("newplea-workzone");
    let data = {};
    newPleaWorkZone.querySelectorAll(".field-textarea-pair").forEach( element => {
        let key = element.querySelector("label").textContent.trim();
        let value = element.querySelector("textarea").value.trim();
        data[key] = value;
    })
    const response = await fetch("/create_plea", {
        method: "POST",
        headers : {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(data)
    });
    if (response.ok) {
        console.log("Успешное создание заявки!")
        newPleaWorkZone.innerHTML = "";
    } else {
        console.log(await response.text());
    }
}
// Нажатие на определенный тип заявки (Сантехник, Электрик и тд.)
async function onPleaTypeClick(pleaType) {
    const response = await fetch("/plea_fields", {
        method: "POST",
        headers : {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({"plea_type_value": pleaType})
    });
    if (response.ok) {
        let newPleaWorkZone = document.getElementById("newplea-workzone");
        newPleaWorkZone.innerHTML = await response.text();
        document.getElementById("send_plea_btn").addEventListener("click", createPleaClick)
    } else {
        console.log(await response.text());
    }
}


// Нажатие на кнопку "Новая заявка" на форме списка заявок
async function onNewPleaClick() {
    const response = await fetch("/types", {
        method: "GET"
    });

    if (response.ok) {
        let pleaPage = document.getElementById("placeholder");
        pleaPage.innerHTML = await response.text();
        //  Заполнение типами возможных заявок
        pleaPage.querySelectorAll('li').forEach(element => {
            element.addEventListener('click', async function () {await onPleaTypeClick(element.textContent.trim())})
        });
        await requestPermission()
    } else {
        console.log(await response.text());
    }
}

// Нажатие на кнопку "Заявки" в панели навигации
async function onPleaClick() {
    const response = await fetch("/plea", {
        method: "GET"
    });

    if (response.ok) {
        let pleaPage = document.getElementById("placeholder");
        pleaPage.innerHTML = await response.text();
        document.getElementById("newplea_btn").addEventListener("click", onNewPleaClick);
    } else {
        console.log(await response.text());
    }
}

document.addEventListener("DOMContentLoaded", function () {
    document.getElementById("plea_btn").addEventListener("click", onPleaClick);
    document.getElementById("news_btn").addEventListener("click", onNewsClick);
})
