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
        const openModal = document.querySelector('[id$="Modal"].flex');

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

        const form = document.getElementById("editTaskForm");
        const titleInput = document.getElementById("editTaskTitle");
        const instructionsInput = document.getElementById("editTaskInstructions");
        const dueDateInput = document.getElementById("editTaskDueDate");

        if (!form || !titleInput || !instructionsInput || !dueDateInput) {
            console.error("Edit task modal elements are missing.");
            return;
        }

        const editUrl = button.dataset.editUrl;

        if (!editUrl) {
            console.error("Task edit URL is missing.");
            return;
        }

        form.action = editUrl;

        titleInput.value = button.dataset.taskTitle || "";
        instructionsInput.value = button.dataset.taskInstructions || "";
        dueDateInput.value = button.dataset.taskDueDate || "";

        const editFileInput = getEditFileInput();

        if (editFileInput) {
            editFileInput.value = "";
            updateFilePreview(editFileInput);
        }

        openModal("editTaskModal");
    };

    window.closeEditTaskModal = function () {
        closeModal("editTaskModal");
    };


    // ==========================================
    // SUBJECT MATERIALS MODAL
    // ==========================================

    window.openMaterialModal = function () {
        openModal("materialModal");
    };

    window.closeMaterialModal = function () {
        closeModal("materialModal");
    };


    // ==========================================
    // SUBJECT ANNOUNCEMENT MODAL
    // ==========================================

    window.openAnnouncementModal = function () {
        const form = document.getElementById("announcementForm");

        if (!form) {
            console.error("Announcement form is missing.");
            return;
        }

        const modalTitle = document.getElementById("announcementModalTitle");

        form.reset();

        if (form.dataset.createUrl) {
            form.action = form.dataset.createUrl;
        } else {
            console.error("Announcement create URL is missing.");
        }

        if (modalTitle) {
            modalTitle.textContent = "Create Announcement";
        }

        openModal("announcementModal");
    };

    window.openEditAnnouncementModal = function (button) {
        if (!button) return;

        const form = document.getElementById("announcementForm");

        if (!form) {
            console.error("Announcement form is missing.");
            return;
        }

        const editUrl = button.dataset.editUrl;

        if (!editUrl) {
            console.error("Announcement edit URL is missing.");
            return;
        }

        const modalTitle = document.getElementById("announcementModalTitle");

        const titleInput = form.querySelector('[name="title"]');
        const messageInput = form.querySelector('[name="message"]');

        form.action = editUrl;

        if (titleInput) {
            titleInput.value = button.dataset.title || "";
        }

        if (messageInput) {
            messageInput.value = button.dataset.message || "";
        }

        if (modalTitle) {
            modalTitle.textContent = "Edit Announcement";
        }

        openModal("announcementModal");
    };

    window.closeAnnouncementModal = function () {
        closeModal("announcementModal");
    };


    // ==========================================
    // TASK FILE UPLOAD
    // ==========================================

    function getEditFileInput() {
        return (
            document.getElementById("edit-task-attachments") ||
            document.getElementById("edit-task-files")
        );
    }

    function formatFileSize(bytes) {
        if (bytes < 1024) {
            return bytes + " B";
        }

        if (bytes < 1024 * 1024) {
            return (bytes / 1024).toFixed(1) + " KB";
        }

        return (bytes / (1024 * 1024)).toFixed(1) + " MB";
    }

    function getPreviewElement(input) {
        if (!input) return null;

        if (input.dataset.preview) {
            return document.getElementById(input.dataset.preview);
        }

        if (input.id === "task-attachments") {
            return document.getElementById("task-file-list");
        }

        if (
            input.id === "edit-task-attachments" ||
            input.id === "edit-task-files"
        ) {
            return document.getElementById("edit-task-file-list");
        }

        return null;
    }

    function getPreviewWrapper(input) {
        if (!input) return null;

        if (input.id === "task-attachments") {
            return document.getElementById("task-selected-files");
        }

        if (
            input.id === "edit-task-attachments" ||
            input.id === "edit-task-files"
        ) {
            return document.getElementById("edit-task-selected-files");
        }

        return null;
    }

    function updateFilePreview(input) {
        if (!input) return;

        const preview = getPreviewElement(input);
        const wrapper = getPreviewWrapper(input);

        if (!preview || !wrapper) return;

        preview.innerHTML = "";

        const files = Array.from(input.files || []);

        if (files.length === 0) {
            wrapper.classList.add("hidden");
            return;
        }

        wrapper.classList.remove("hidden");

        files.forEach(function (file, index) {
            const item = document.createElement("div");

            item.className =
                "flex items-center justify-between gap-3 p-3 " +
                "border border-slate-200 rounded-lg bg-slate-50";

            const details = document.createElement("div");
            details.className = "min-w-0 flex-1";

            const name = document.createElement("p");
            name.className =
                "text-xs font-semibold text-slate-700 truncate";
            name.textContent = file.name;

            const size = document.createElement("p");
            size.className = "text-[11px] text-slate-400 mt-1";
            size.textContent = formatFileSize(file.size);

            details.appendChild(name);
            details.appendChild(size);

            const removeButton = document.createElement("button");
            removeButton.type = "button";
            removeButton.className =
                "shrink-0 w-7 h-7 rounded-md flex items-center " +
                "justify-center text-slate-400 hover:text-red-600 " +
                "hover:bg-red-50 transition";
            removeButton.title = "Remove file";
            removeButton.setAttribute("aria-label", "Remove " + file.name);

            const icon = document.createElement("i");
            icon.setAttribute("data-lucide", "x");
            icon.className = "w-4 h-4";

            removeButton.appendChild(icon);

            removeButton.addEventListener("click", function () {
                removeSelectedFile(input, index);
            });

            item.appendChild(details);
            item.appendChild(removeButton);

            preview.appendChild(item);
        });

        if (typeof lucide !== "undefined") {
            lucide.createIcons();
        }
    }

    function removeSelectedFile(input, index) {
        if (!input || !input.files) return;

        const transfer = new DataTransfer();

        Array.from(input.files).forEach(function (file, fileIndex) {
            if (fileIndex !== index) {
                transfer.items.add(file);
            }
        });

        input.files = transfer.files;

        updateFilePreview(input);
    }

    function clearSelectedFiles(input) {
        if (!input) return;

        input.value = "";
        updateFilePreview(input);
    }

    function initializeTaskFileUploads() {
        const inputs = [
            document.getElementById("task-attachments"),
            getEditFileInput()
        ];

        inputs.forEach(function (input) {
            if (!input) return;

            input.addEventListener("change", function () {
                updateFilePreview(input);
            });

            const dropZone = input.dataset.dropzone
                ? document.getElementById(input.dataset.dropzone)
                : null;

            if (!dropZone) return;

            ["dragenter", "dragover"].forEach(function (eventName) {
                dropZone.addEventListener(eventName, function (event) {
                    event.preventDefault();
                    event.stopPropagation();

                    dropZone.classList.add(
                        "border-blue-500",
                        "bg-blue-50"
                    );
                });
            });

            ["dragleave", "drop"].forEach(function (eventName) {
                dropZone.addEventListener(eventName, function (event) {
                    event.preventDefault();
                    event.stopPropagation();

                    dropZone.classList.remove(
                        "border-blue-500",
                        "bg-blue-50"
                    );
                });
            });

            dropZone.addEventListener("drop", function (event) {
                const droppedFiles = event.dataTransfer.files;

                if (!droppedFiles.length) return;

                const transfer = new DataTransfer();

                Array.from(input.files || []).forEach(function (file) {
                    transfer.items.add(file);
                });

                Array.from(droppedFiles).forEach(function (file) {
                    transfer.items.add(file);
                });

                input.files = transfer.files;

                updateFilePreview(input);
            });
        });

        const clearTaskFilesButton = document.getElementById(
            "task-clear-files"
        );

        if (clearTaskFilesButton) {
            clearTaskFilesButton.addEventListener("click", function () {
                clearSelectedFiles(
                    document.getElementById("task-attachments")
                );
            });
        }

        const clearEditFilesButton = document.getElementById(
            "edit-task-clear-files"
        );

        if (clearEditFilesButton) {
            clearEditFilesButton.addEventListener("click", function () {
                clearSelectedFiles(getEditFileInput());
            });
        }
    }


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
        const materialModal = document.getElementById("materialModal");
        const announcementModal = document.getElementById("announcementModal");

        if (subjectModal && subjectModal.dataset.show === "true") {
            openModal("subjectModal");
        }

        if (taskModal && taskModal.dataset.show === "true") {
            openModal("taskModal");
        }

        if (editTaskModal && editTaskModal.dataset.show === "true") {
            openModal("editTaskModal");
        }

        if (materialModal && materialModal.dataset.show === "true") {
            openModal("materialModal");
        }

        if (announcementModal && announcementModal.dataset.show === "true") {
            openModal("announcementModal");
        }

        initializeTaskFileUploads();
    }


    // ==========================================
    // CLICK EVENTS
    // ==========================================

    document.addEventListener("click", function (event) {
        if (!(event.target instanceof Element)) return;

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

        const modalIds = [
            "subjectModal",
            "taskModal",
            "editTaskModal",
            "materialModal",
            "announcementModal"
        ];

        if (modalIds.includes(event.target.id)) {
            closeModal(event.target.id);
            return;
        }

        if (event.target.closest("[data-delete-cancel]")) {
            closeDeleteModal();
            return;
        }

        if (event.target.id === "deleteConfirmModal") {
            closeDeleteModal();
            return;
        }

        if (event.target.closest("#confirmDeleteButton")) {
            confirmDelete();
            return;
        }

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

        if (form.dataset.deleteConfirmed === "true") {
            delete form.dataset.deleteConfirmed;
            return;
        }

        event.preventDefault();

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
        closeModal("materialModal");
        closeModal("announcementModal");
        closeDeleteModal();
    });


    // ==========================================
    // INITIALIZE
    // ==========================================

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initializeModals);
    } else {
        initializeModals();
    }

})();