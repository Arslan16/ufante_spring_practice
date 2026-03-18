async function onNewPleaClick() {
    console.log("onNewPleaClick")
    const response = await fetch("/newplea", {
        method: "GET"
    });

    if (response.ok) {
        pleaPage = document.getElementById("plea");
        pleaPage.innerHTML = await response.text();
    } else {
        console.log(await response.text());
    }
}


async function onPleaClick() {
    const response = await fetch("/plea", {
        method: "GET"
    });

    if (response.ok) {
        pleaPage = document.getElementById("plea");
        pleaPage.innerHTML = await response.text();
        document.getElementById("newplea_btn").addEventListener("click", onNewPleaClick)
    } else {
        console.log(await response.text());
    }
}

document.addEventListener("DOMContentLoaded", function () {
    document.getElementById("plea_btn").addEventListener("click", onPleaClick);
})

