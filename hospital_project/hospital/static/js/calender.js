document.addEventListener('DOMContentLoaded', function () {

var calendarEl = document.getElementById('calendar');

var calendar = new FullCalendar.Calendar(calendarEl, {

initialView: 'dayGridMonth',

editable: true,

events: '/appointments/json/',

eventDrop: function(info) {

fetch('/appointments/update/', {

method: 'POST',

headers: {
'Content-Type': 'application/json',
'X-CSRFToken': getCookie('csrftoken')
},

body: JSON.stringify({
id: info.event.id,
date: info.event.startStr
})

})

}

});

calendar.render();

});


function getCookie(name) {

let cookieValue = null;

if (document.cookie && document.cookie !== '') {

const cookies = document.cookie.split(';');

for (let i = 0; i < cookies.length; i++) {

const cookie = cookies[i].trim();

if (cookie.substring(0, name.length + 1) === (name + '=')) {

cookieValue = decodeURIComponent(cookie.substring(name.length + 1));

break;

}

}

}

return cookieValue;

}
