// static/js/nepali_date.js
document.addEventListener('DOMContentLoaded', function () {
    // Initialize Nepali Datepicker for all inputs with class 'nepali-datepicker'
    const datepickers = document.querySelectorAll('.nepali-datepicker');
    datepickers.forEach(function (input) {
        if (typeof NepaliDatePicker !== 'undefined') {
            NepaliDatePicker.add(input, {
                dateFormat: 'YYYY-MM-DD',
                language: 'english',
                closeOnSelect: true,
                ndpYear: true,
                ndpMonth: true,
                ndpYearStart: 2070,
                ndpYearEnd: 2090
            });
        } else {
            console.error('NepaliDatePicker is not loaded. Check CDN or local files.');
        }
    });
});