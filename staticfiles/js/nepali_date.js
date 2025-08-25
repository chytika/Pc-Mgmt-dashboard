// static/js/nepali_date.js
document.addEventListener('DOMContentLoaded', function () {
    // Initialize Nepali Datepicker for all inputs with class 'nepali-datepicker'
    const datepickers = document.querySelectorAll('.nepali-datepicker');
    datepickers.forEach(function (input) {
        NepaliDatePicker.add(input, {
            dateFormat: 'YYYY-MM-DD',
            language: 'english', // Use English for consistency, can change to Nepali if needed
            closeOnSelect: true
        });
    });
});