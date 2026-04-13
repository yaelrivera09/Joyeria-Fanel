// Siempre regresar al inicio si se usa el botón atrás

window.addEventListener("popstate", function () {

    window.location.href = "/"

});