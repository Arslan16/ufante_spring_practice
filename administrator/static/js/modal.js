export async function modalSaveOnClick(row_id) {
    const modalBackground = document.querySelector(".modalBackground");
    const modalWindow = document.querySelector(".modalWindow");
    var dataToSave = {"id": row_id};
    modalWindow.querySelectorAll("label").forEach(label => {
        var labelText = label.childNodes[0].textContent.trim();
        var textArea = label.querySelector("textarea, select");
        if (textArea) {
            dataToSave[labelText] = textArea.value;
        }
    })

    const response = await fetch("./save_plea", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(dataToSave)
    });

    if (response.ok) {
        modalBackground.style.display = "none";
        // Находим блок с заявкой по data-plea-id
        const pleaDiv = document.querySelector(`.single-plea[data-plea-id='${row_id}']`);
        if (pleaDiv) {
            const result = await response.json();
            console.log(result);
            // Обновляем содержимое
            pleaDiv.innerHTML = `
                <p>Тип: ${result.plea['Тип заявки']}</p>
                <p>Адрес: ${result.plea['Адрес']}</p>
                <p>Статус: ${result.plea['Статус заявки']}</p>
                <p>Дата: ${result.plea['Дата создания']}</p>
            `;
        }
    } else {
        console.log(response.text());
    }
}
