(() => {
  'use strict';

  const VALID_STATUSES = ['Pending', 'In Progress', 'Completed'];

  const tasksTbody = document.getElementById('tasks-tbody');
  const filterForm = document.getElementById('filter-form');
  const filterSearch = document.getElementById('filter-search');
  const filterStatus = document.getElementById('filter-status');
  const filterPriority = document.getElementById('filter-priority');
  const filterCategory = document.getElementById('filter-category');
  const resetFiltersBtn = document.getElementById('reset-filters-btn');
  const statusBanner = document.getElementById('status-banner');

  const taskDialog = document.getElementById('task-dialog');
  const taskDialogTitle = document.getElementById('task-dialog-title');
  const taskForm = document.getElementById('task-form');
  const taskFormError = document.getElementById('task-form-error');
  const taskIdInput = document.getElementById('task-id-input');
  const taskTitleInput = document.getElementById('task-title-input');
  const taskDescInput = document.getElementById('task-desc-input');
  const taskStatusInput = document.getElementById('task-status-input');
  const taskPriorityInput = document.getElementById('task-priority-input');
  const taskCategoryInput = document.getElementById('task-category-input');
  const taskAssigneeInput = document.getElementById('task-assignee-input');
  const saveTaskBtn = document.getElementById('save-task-btn');

  const deleteDialog = document.getElementById('delete-dialog');
  const deleteTaskName = document.getElementById('delete-task-name');

  let pendingDeleteId = null;
  let searchDebounceTimer = null;
  let bannerTimer = null;

  // Light-dismiss fallback for browsers without native dialog closedby="any"
  if (!('closedBy' in HTMLDialogElement.prototype)) {
    const isOutside = (event, dialog) => {
      const rect = dialog.getBoundingClientRect();
      return (
        event.clientX < rect.left ||
        event.clientX > rect.right ||
        event.clientY < rect.top ||
        event.clientY > rect.bottom
      );
    };

    for (const dialog of document.querySelectorAll('dialog[closedby="any"]')) {
      let pressedOutside = false;
      dialog.addEventListener('pointerdown', (e) => {
        pressedOutside = isOutside(e, dialog);
      });
      dialog.addEventListener('pointerup', (e) => {
        if (pressedOutside && isOutside(e, dialog)) {
          dialog.close('');
        }
      });
    }
  }

  function showBanner(message, isError = false) {
    statusBanner.textContent = message;
    statusBanner.classList.toggle('toast-banner--error', isError);
    statusBanner.hidden = false;
    window.clearTimeout(bannerTimer);
    bannerTimer = window.setTimeout(() => {
      statusBanner.hidden = true;
    }, 4500);
  }

  function updateStatsUI(stats) {
    if (!stats) return;
    document.getElementById('stat-total').textContent = stats.total;
    document.getElementById('stat-completed').textContent = stats.completed;
    document.getElementById('stat-in-progress').textContent = stats.in_progress;
    document.getElementById('stat-pending').textContent = stats.pending;
    document.getElementById('stat-rate').textContent = stats.completion_rate;
    document.getElementById('progress-label').textContent = `${stats.completion_rate}%`;

    const progressBar = document.getElementById('completion-progress-bar');
    progressBar.style.width = `${stats.completion_rate}%`;
    progressBar.parentElement.setAttribute('aria-valuenow', String(stats.completion_rate));
  }

  function statusClass(status) {
    return `status-${status.toLowerCase().replace(/\s+/g, '-')}`;
  }

  function renderTasksTable(tasks) {
    tasksTbody.replaceChildren();

    if (!tasks || tasks.length === 0) {
      const emptyRow = document.createElement('tr');
      emptyRow.className = 'empty-row';
      const td = document.createElement('td');
      td.colSpan = 7;
      td.className = 'text-center py-4 text-secondary-custom';
      td.textContent = 'No tasks match your filters. Create a new task to get started.';
      emptyRow.appendChild(td);
      tasksTbody.appendChild(emptyRow);
      return;
    }

    for (const task of tasks) {
      const tr = document.createElement('tr');
      tr.dataset.taskId = String(task.id);

      const idCell = document.createElement('th');
      idCell.scope = 'row';
      idCell.className = 'mono-text';
      idCell.textContent = `#${task.id}`;

      const taskCell = document.createElement('td');
      const titleDiv = document.createElement('div');
      titleDiv.className = 'task-title';
      titleDiv.textContent = task.title;
      taskCell.appendChild(titleDiv);
      if (task.description) {
        const descDiv = document.createElement('div');
        descDiv.className = 'task-desc';
        descDiv.textContent = task.description;
        taskCell.appendChild(descDiv);
      }

      const categoryCell = document.createElement('td');
      const categoryChip = document.createElement('span');
      categoryChip.className = 'tag-chip';
      categoryChip.textContent = task.category;
      categoryCell.appendChild(categoryChip);

      const priorityCell = document.createElement('td');
      const priorityBadge = document.createElement('span');
      priorityBadge.className = `priority-badge priority-badge--${task.priority.toLowerCase()}`;
      priorityBadge.textContent = task.priority;
      priorityCell.appendChild(priorityBadge);

      const statusCell = document.createElement('td');
      const select = document.createElement('select');
      select.className = `form-select form-select-sm status-inline-select ${statusClass(task.status)}`;
      select.dataset.taskId = String(task.id);
      select.setAttribute('aria-label', `Status for task ${task.title}`);
      for (const st of VALID_STATUSES) {
        const opt = document.createElement('option');
        opt.value = st;
        opt.textContent = st;
        opt.selected = st === task.status;
        select.appendChild(opt);
      }
      statusCell.appendChild(select);

      const assigneeCell = document.createElement('td');
      assigneeCell.className = 'text-secondary-custom';
      assigneeCell.textContent = task.assignee;

      const actionsCell = document.createElement('td');
      const actionsWrap = document.createElement('div');
      actionsWrap.className = 'd-flex gap-2';

      const editBtn = document.createElement('button');
      editBtn.type = 'button';
      editBtn.className = 'btn btn-sm btn-outline-info edit-task-btn';
      editBtn.dataset.taskId = String(task.id);
      editBtn.setAttribute('aria-label', `Edit task ${task.title}`);
      editBtn.textContent = 'Edit';

      const deleteBtn = document.createElement('button');
      deleteBtn.type = 'button';
      deleteBtn.className = 'btn btn-sm btn-outline-danger delete-task-btn';
      deleteBtn.dataset.taskId = String(task.id);
      deleteBtn.dataset.taskTitle = task.title;
      deleteBtn.setAttribute('aria-label', `Delete task ${task.title}`);
      deleteBtn.textContent = 'Delete';

      actionsWrap.append(editBtn, deleteBtn);
      actionsCell.appendChild(actionsWrap);

      tr.append(idCell, taskCell, categoryCell, priorityCell, statusCell, assigneeCell, actionsCell);
      tasksTbody.appendChild(tr);
    }
  }

  async function fetchTasks() {
    const params = new URLSearchParams({
      q: filterSearch.value.trim(),
      status: filterStatus.value,
      priority: filterPriority.value,
      category: filterCategory.value,
    });
    try {
      const response = await fetch(`/api/tasks?${params.toString()}`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Failed to load tasks.');
      }
      renderTasksTable(data.tasks);
      updateStatsUI(data.stats);
    } catch (err) {
      showBanner(err.message || 'Unable to load tasks.', true);
    }
  }

  function openCreateDialog() {
    taskDialogTitle.textContent = 'Create New Task';
    saveTaskBtn.textContent = 'Create Task';
    taskForm.reset();
    taskIdInput.value = '';
    taskStatusInput.value = 'Pending';
    taskPriorityInput.value = 'Medium';
    taskCategoryInput.value = 'General';
    taskAssigneeInput.value = 'Unassigned';
    taskFormError.hidden = true;
    taskDialog.showModal();
  }

  async function openEditDialog(taskId) {
    try {
      const response = await fetch(`/api/tasks/${taskId}`);
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Task not found.');
      }
      const task = data.task;
      taskDialogTitle.textContent = `Edit Task #${task.id}`;
      saveTaskBtn.textContent = 'Save Changes';
      taskIdInput.value = String(task.id);
      taskTitleInput.value = task.title;
      taskDescInput.value = task.description;
      taskStatusInput.value = task.status;
      taskPriorityInput.value = task.priority;
      taskCategoryInput.value = task.category;
      taskAssigneeInput.value = task.assignee;
      taskFormError.hidden = true;
      taskDialog.showModal();
    } catch (err) {
      showBanner(err.message || 'Unable to open task editor.', true);
    }
  }

  async function handleTaskSubmit(event) {
    event.preventDefault();
    taskFormError.hidden = true;

    const title = taskTitleInput.value.trim();
    if (!title) {
      taskFormError.textContent = 'Task title is required.';
      taskFormError.hidden = false;
      taskTitleInput.focus();
      return;
    }

    const payload = {
      title,
      description: taskDescInput.value.trim(),
      status: taskStatusInput.value,
      priority: taskPriorityInput.value,
      category: taskCategoryInput.value,
      assignee: taskAssigneeInput.value.trim() || 'Unassigned',
    };

    const existingId = taskIdInput.value;
    const isEdit = Boolean(existingId);
    const url = isEdit ? `/api/tasks/${existingId}` : '/api/tasks';
    const method = isEdit ? 'PUT' : 'POST';

    saveTaskBtn.disabled = true;
    try {
      const response = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Failed to save task.');
      }
      taskDialog.close('saved');
      await fetchTasks();
      showBanner(isEdit ? `Task #${existingId} updated.` : `Task #${data.task.id} created.`);
    } catch (err) {
      taskFormError.textContent = err.message || 'Could not save task.';
      taskFormError.hidden = false;
    } finally {
      saveTaskBtn.disabled = false;
    }
  }

  async function handleStatusChange(taskId, newStatus, selectEl) {
    try {
      const response = await fetch(`/api/tasks/${taskId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Failed to update status.');
      }
      selectEl.className = `form-select form-select-sm status-inline-select ${statusClass(newStatus)}`;
      updateStatsUI(data.stats);
      showBanner(`Task #${taskId} moved to ${newStatus}.`);
    } catch (err) {
      showBanner(err.message || 'Status update failed.', true);
      await fetchTasks();
    }
  }

  async function refreshTelemetry() {
    try {
      const [healthRes, devopsRes] = await Promise.all([
        fetch('/api/health'),
        fetch('/api/devops'),
      ]);
      const health = await healthRes.json();
      const devops = await devopsRes.json();

      const headerBadge = document.getElementById('header-health-badge');
      const headerText = document.getElementById('header-health-text');
      const isHealthy = health.status === 'healthy';
      headerBadge.className = `status-pill ${isHealthy ? 'status-pill--healthy' : 'status-pill--danger'}`;
      headerText.textContent = isHealthy ? 'System Healthy' : 'Degraded';

      document.getElementById('stat-health').textContent = devops.deployment.container_health;
      document.getElementById('stat-db-status').textContent =
        devops.deployment.database_connected ? 'Connected' : 'Disconnected';
      document.getElementById('git-branch').textContent = devops.git.branch;
      document.getElementById('git-commit').textContent = devops.git.commit;
      document.getElementById('git-remote').textContent = devops.git.remote_url;
      document.getElementById('git-message').textContent = devops.git.last_commit_message;
      document.getElementById('docker-image').textContent = devops.deployment.docker_image;
      document.getElementById('docker-health').textContent = devops.deployment.container_health;
      document.getElementById('docker-runtime').textContent = devops.deployment.runtime;
      document.getElementById('docker-hostname').textContent = devops.deployment.hostname;
      document.getElementById('deploy-version').textContent = `v${devops.deployment.version}`;
      document.getElementById('deploy-env').textContent = devops.deployment.environment;
      document.getElementById('deploy-uptime').textContent = `${devops.deployment.uptime_seconds}s`;

      showBanner('System health and DevOps telemetry refreshed.');
    } catch (_err) {
      showBanner('Failed to refresh DevOps telemetry.', true);
    }
  }

  // Event bindings
  document.getElementById('open-create-task-btn').addEventListener('click', openCreateDialog);
  document.getElementById('open-create-task-secondary-btn').addEventListener('click', openCreateDialog);
  document.getElementById('close-task-dialog-btn').addEventListener('click', () => taskDialog.close(''));
  document.getElementById('cancel-task-dialog-btn').addEventListener('click', () => taskDialog.close(''));
  document.getElementById('refresh-telemetry-btn').addEventListener('click', refreshTelemetry);
  taskForm.addEventListener('submit', handleTaskSubmit);

  taskDialog.addEventListener('close', () => {
    taskDialog.returnValue = '';
  });

  filterForm.addEventListener('submit', (e) => {
    e.preventDefault();
    fetchTasks();
  });

  filterSearch.addEventListener('input', () => {
    window.clearTimeout(searchDebounceTimer);
    searchDebounceTimer = window.setTimeout(fetchTasks, 220);
  });

  resetFiltersBtn.addEventListener('click', () => {
    filterForm.reset();
    fetchTasks();
  });

  tasksTbody.addEventListener('click', (event) => {
    const editBtn = event.target.closest('.edit-task-btn');
    if (editBtn) {
      openEditDialog(editBtn.dataset.taskId);
      return;
    }
    const deleteBtn = event.target.closest('.delete-task-btn');
    if (deleteBtn) {
      pendingDeleteId = deleteBtn.dataset.taskId;
      deleteTaskName.textContent = deleteBtn.dataset.taskTitle || `#${pendingDeleteId}`;
      deleteDialog.showModal();
    }
  });

  tasksTbody.addEventListener('change', (event) => {
    const select = event.target.closest('.status-inline-select');
    if (select) {
      handleStatusChange(select.dataset.taskId, select.value, select);
    }
  });

  deleteDialog.addEventListener('close', async () => {
    const action = deleteDialog.returnValue;
    deleteDialog.returnValue = '';
    if (action !== 'confirm' || !pendingDeleteId) {
      pendingDeleteId = null;
      return;
    }

    const idToDelete = pendingDeleteId;
    pendingDeleteId = null;
    try {
      const response = await fetch(`/api/tasks/${idToDelete}`, { method: 'DELETE' });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || 'Failed to delete task.');
      }
      await fetchTasks();
      showBanner(`Task #${idToDelete} deleted.`);
    } catch (err) {
      showBanner(err.message || 'Unable to delete task.', true);
    }
  });
})();
