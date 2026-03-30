document.addEventListener("DOMContentLoaded", function(){

let dateInput = document.querySelector("#id_appointment_date")
let timeSelect = document.querySelector("#id_appointment_time")

if(!dateInput) return

dateInput.addEventListener("change", function(){

fetch("/appointments/booked/?date="+this.value)

.then(res => res.json())

.then(data => {

let booked = data.booked

for(let option of timeSelect.options){

if(booked.includes(option.value)){

option.disabled = true

}

}

})

})

})
return JsonResponse({
"booked": ["09:00","09:10","09:20"]
})
