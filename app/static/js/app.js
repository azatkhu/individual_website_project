// 1. Находим наши элементы на странице
const searchBox = document.getElementById("searchBox");
const idSelect = document.getElementById("idSelect");

// 2. Слушаем событие "input" (срабатывает при каждом нажатии клавиши)
searchBox.addEventListener("input", function() {
    
    // Берем текст из поля и делаем его строчными буквами (чтобы поиск был нечувствителен к регистру)
    const text = searchBox.value.toLowerCase();
    
    // 3. Перебираем ВСЕ элементы (options) внутри выпадающего списка
    for (let option of idSelect.options) {
        const optionText = option.text.toLowerCase();
        
        // 4. Если текст опции совпадает с тем, что мы ищем...
        if (optionText.includes(text)) {
            option.style.display = "";       // ...показываем её
        } else {
            option.style.display = "none";   // ...иначе скрываем
        }
    }
});
