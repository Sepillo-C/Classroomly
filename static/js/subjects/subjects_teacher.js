(function () {
    "use strict";

    // ==========================================
    // MODAL HELPERS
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

    function closeModal(id) {
        const modal = document.getElementById(id);

        if (!modal) return;

        modal.classList.add("hidden");
        modal.classList.remove("flex");

        restoreBodyScroll();
    }

    function restoreBodyScroll() {
        const openModal = document.querySelector(
            '[id$="Modal"].flex'
        );

        if (!openModal) {
            document.body.style.overflow = "";
        }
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
    // ADD TASK MODAL
    // ==========================================

    window.openTaskModal = function () {
        openModal("taskModal");
    };

    window.closeTaskModal = function () {
        closeModal("taskModal");
    };


    // ==========================================
    // EDIT TASK MODAL
    // ==========================================

    window.openEditTaskModal = function (button) {
        if (!button) return;

        const modal = document.getElementById("editTaskModal");
        const form = document.getElementById("editTaskForm");

        const titleInput = document.getElementById("editTaskTitle");
        const instructionsInput = document.getElementById(
            "editTaskInstructions"
        );
        const dueDateInput = document.getElementById("editTaskDueDate");

        if (
            !modal ||
            !form ||
            !titleInput ||
            !instructionsInput ||
            !dueDateInput
        ) {
            console.error("Edit task modal elements are missing.");
            return;
        }

        const editUrl = button.dataset.editUrl;

        if (!editUrl) {
            console.error("Task edit URL is missing.");
            return;
        }

        // Set the form destination.
        form.action = editUrl;

        // Populate the existing task information.
        titleInput.value = button.dataset.taskTitle || "";

        instructionsInput.value =
            button.dataset.taskInstructions || "";

        dueDateInput.value =
            button.dataset.taskDueDate || "";

        // Open the modal.
        openModal("editTaskModal");
    };

    window.closeEditTaskModal = function () {
        closeModal("editTaskModal");
    };


    // ==========================================
    // DELETE CONFIRMATION
    // ==========================================

    let pendingDeleteForm = null;

    function openDeleteModal(form) {
        const modal = document.getElementById("deleteConfirmModal");
        const title = document.getElementById("deleteConfirmTitle");
        const message = document.getElementById("deleteConfirmMessage");

        if (!modal || !title || !message) {
            console.error("Delete confirmation modal is missing.");
            return false;
        }

        pendingDeleteForm = form;

        title.textContent =
            form.dataset.deleteTitle || "Confirm Deletion";

        message.textContent =
            form.dataset.deleteMessage ||
            "Are you sure you want to delete this item?";

        openModal("deleteConfirmModal");

        return true;
    }

    function closeDeleteModal() {
        const modal = document.getElementById("deleteConfirmModal");

        if (modal) {
            modal.classList.add("hidden");
            modal.classList.remove("flex");
        }

        pendingDeleteForm = null;

        restoreBodyScroll();
    }

    function confirmDelete() {
        if (!pendingDeleteForm) return;

        const form = pendingDeleteForm;

        pendingDeleteForm = null;

        form.dataset.deleteConfirmed = "true";

        closeDeleteModal();

        form.requestSubmit();
    }


    // ==========================================
    // COPY SUBJECT CODE
    // ==========================================

    async function copySubjectCode(button) {
        const value = button.dataset.copyValue;

        if (!value) return;

        try {
            await navigator.clipboard.writeText(value);

            const originalHTML = button.innerHTML;

            button.innerHTML =
                '<i data-lucide="check" class="w-[15px] h-[15px]"></i>';

            button.title = "Copied!";

            if (typeof lucide !== "undefined") {
                lucide.createIcons();
            }

            setTimeout(function () {
                button.innerHTML = originalHTML;
                button.title = "Copy enrollment code";

                if (typeof lucide !== "undefined") {
                    lucide.createIcons();
                }
            }, 1800);

        } catch (error) {
            console.error("Unable to copy subject code:", error);

            window.prompt("Copy this subject code:", value);
        }
    }


    // ==========================================
    // INITIALIZE MODALS
    // ==========================================

    function initializeModals() {
        const subjectModal = document.getElementById("subjectModal");
        const taskModal = document.getElementById("taskModal");
        const editTaskModal = document.getElementById("editTaskModal");

        if (subjectModal && subjectModal.dataset.show === "true") {
            openModal("subjectModal");
        }

        if (taskModal && taskModal.dataset.show === "true") {
            openModal("taskModal");
        }

        // Reopen the edit modal when the server returns validation errors.
        if (
            editTaskModal &&
            editTaskModal.dataset.show === "true"
        ) {
            openModal("editTaskModal");
        }
    }


    // ==========================================
    // CLICK EVENTS
    // ==========================================

    document.addEventListener("click", function (event) {

        if (!(event.target instanceof Element)) return;


        // OPEN MODAL
        const openButton = event.target.closest("[data-modal-open]");

        if (openButton) {
            event.preventDefault();
            openModal(openButton.dataset.modalOpen);
            return;
        }


        // CLOSE MODAL
        const closeButton = event.target.closest("[data-modal-close]");

        if (closeButton) {
            event.preventDefault();
            closeModal(closeButton.dataset.modalClose);
            return;
        }


        // SUBJECT MODAL BACKDROP
        if (event.target.id === "subjectModal") {
            closeModal("subjectModal");
            return;
        }


        // ADD TASK MODAL BACKDROP
        if (event.target.id === "taskModal") {
            closeModal("taskModal");
            return;
        }


        // EDIT TASK MODAL BACKDROP
        if (event.target.id === "editTaskModal") {
            closeModal("editTaskModal");
            return;
        }


        // DELETE MODAL CANCEL
        if (event.target.closest("[data-delete-cancel]")) {
            closeDeleteModal();
            return;
        }


        // DELETE MODAL BACKDROP
        if (event.target.id === "deleteConfirmModal") {
            closeDeleteModal();
            return;
        }


        // CONFIRM DELETE
        if (event.target.closest("#confirmDeleteButton")) {
            confirmDelete();
            return;
        }


        // COPY SUBJECT CODE
        const copyButton = event.target.closest("[data-copy-value]");

        if (copyButton) {
            event.preventDefault();
            copySubjectCode(copyButton);
        }

    });


    // ==========================================
    // DELETE FORM SUBMISSION
    // ==========================================

    document.addEventListener("submit", function (event) {

        const form = event.target;

        if (!(form instanceof HTMLFormElement)) return;

        if (!form.matches("[data-delete-confirm]")) return;

        // Allow the confirmed submission.
        if (form.dataset.deleteConfirmed === "true") {
            delete form.dataset.deleteConfirmed;
            return;
        }

        event.preventDefault();

        // If the confirmation modal is missing, use browser confirmation.
        if (!openDeleteModal(form)) {
            if (window.confirm("Are you sure you want to delete this item?")) {
                form.dataset.deleteConfirmed = "true";
                form.requestSubmit();
            }
        }

    });


    // ==========================================
    // ESCAPE KEY
    // ==========================================

    document.addEventListener("keydown", function (event) {

        if (event.key !== "Escape") return;

        closeModal("subjectModal");
        closeModal("taskModal");
        closeModal("editTaskModal");
        closeDeleteModal();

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