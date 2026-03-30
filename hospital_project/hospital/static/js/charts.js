document.addEventListener("DOMContentLoaded", function(){

var ctx = document.getElementById('statsChart');

if(!ctx) return;

var chart = new Chart(ctx, {

type: 'bar',

data: {

labels: ['Doctors','Patients','Appointments','Blood Units'],

datasets: [{

label: 'Hospital Statistics',

data: [

window.stats.doctors,

window.stats.patients,

window.stats.appointments,

window.stats.blood

],

borderWidth: 1

}]

},

options: {

responsive: true,

scales: {

y: {

beginAtZero: true

}

}

}

});

});
