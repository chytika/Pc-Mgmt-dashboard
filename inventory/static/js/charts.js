// static/js/charts.js
document.addEventListener('DOMContentLoaded', function () {
    const ctx = document.getElementById('deviceTypeChart').getContext('2d');
    const labels = deviceTypes.map(item => item.brand);
    const data = deviceTypes.map(item => item.count);
    
    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF'],
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: true,
                    text: 'Device Types Distribution'
                }
            }
        }
    });
});