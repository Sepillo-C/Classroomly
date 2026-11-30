(function () {
    "use strict";

    // ==========================================
    // OPEN MODAL
    // ==========================================

    function openModal(id) {
        const modal = document.getElementById(id);

        if (!modal) {
            console.error("Modal not found:", id);
            return;
        }

        modal.classList.remove("hidden");
        modal.classList.add("flex");

        document.body.style.overflow = "hidden";
    }


    // ==========================================
    // CLOSE MODAL
    // ==========================================

    function closeModal(id) {
        const modal = document.getElementById(id);

        if (!modal) return;

        modal.classList.add("hidden");
        modal.classList.remove("flex");

        document.body.style.overflow = "";
    }


    // ==========================================
    // SUBJECT MODAL
    // ==========================================

    window.openSubjectModal = function () {
        openModal("subjectModal");
    };

    window.closeSubjectModal = function () {
        closeModal("subjectModal");
    };


    // ==========================================
    // TASK MODAL
    // ==========================================

    window.openTaskModal = function () {
        openModal("taskModal");
    };

    window.closeTaskModal = function () {
        closeModal("taskModal");
    };


    // ==========================================
    // DATA ATTRIBUTE MODALS
    // ==========================================

    function initializeModals() {
        const subjectModal = document.getElementById("subjectModal");
        const taskModal = document.getElementById("taskModal");

        if (subjectModal && subjectModal.dataset.show === "true") {
            openModal("subjectModal");
        }

        if (taskModal && taskModal.dataset.show === "true") {
            openModal("taskModal");
        }
    }


    // ==========================================
    // CLICK EVENTS
    // ==========================================

    document.addEventListener("click", function (event) {

        const openButton = event.target.closest("[data-modal-open]");

        if (openButton) {
            event.preventDefault();
            openModal(openButton.dataset.modalOpen);
            return;
        }

        const closeButton = event.target.closest("[data-modal-close]");

        if (closeButton) {
            event.preventDefault();
            closeModal(closeButton.dataset.modalClose);
            return;
        }

        if (
            event.target.id === "subjectModal" ||
            event.target.id === "taskModal"
        ) {
            closeModal(event.target.id);
        }

    });


    // ==========================================
    // ESCAPE KEY
    // ==========================================

    document.addEventListener("keydown", function (event) {

        if (event.key === "Escape") {
            closeModal("subjectModal");
            closeModal("taskModal");
        }

    });


    // ==========================================
    // INITIALIZE
    // ==========================================

    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initializeModals
        );

    } else {

        initializeModals();

    }

})();