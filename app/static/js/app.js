(() => {
  'use strict';

  const STATUSES = ['Pending', 'In Progress', 'Completed'];
  const tbody = document.getElementById('tasks-tbody');
  const banner = document.getElementById('status-banner');
  const filterForm = document.getElementById('filter-form');
  const searchInput = document.getElementById('filter-search');
  const statusFilter = document.getElementById('filter-status');
  const priorityFilter = document.getElementById('filter-priority');

  const taskDialog = document.getElementById('task-dialog');
  const taskForm = document.getElementById('task-form');
  const formError = document.getElementById('form-error');
  const dialogTitle = document.getElementById('dialog-title');
  const taskIdInput = document.getElementById('task-id');
  const taskTitleInput = document.getElementById('task-title');
  const taskDescInput = document.getElementById('task-desc');
  const taskStatusInput = document.getElementById('task-status');
  const taskPriorityInput = document.getElementById('task-priority');

  const deleteDialog = document.getElementById('delete-dialog');
  const deleteTaskName = document.getElementById('delete-task-name');
  let deleteId = null;

  function notify(msg) {
    banner.textContent = msg;
    banner.hidden = false;
    setTimeout(() => { banner.hidden = true; }, 3500);
  }

  function updateStats(stats) {
    if (!stats) return;
    document.getElementById('stat-total').textContent = stats.total;
    document.getElementById('stat-completed').textContent = stats.completed;
    document.getElementById('stat-in-progress').textContent = stats.in_progress;
    document.getElementById('stat-pending').textContent = stats.pending;
  }

  function renderRows(tasks) {
    tbody.replaceChildren();
    if (!tasks.length) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 5;
      td.className = 'text-center py-4 text-muted-light';
      td.textContent = 'No tasks found.';
      tr.appendChild(td);
      tbody.appendChild(tr);
      return;
    }

    for (const task of tasks) {
      const tr = document.createElement('tr');

      const th = document.createElement('th');
      th.scope = 'row';
      th.className = 'text-info';
      th.textContent = `#${task.id}`;

      const tdTitle = document.createElement('td');
      const titleDiv = document.createElement('div');
      titleDiv.className = 'fw-semibold';
      titleDiv.textContent = task.title;
      tdTitle.appendChild(titleDiv);
      if (task.description) {
        const descDiv = document.createElement('div');
        descDiv.className = 'small text-muted-light';
        descDiv.textContent = task.description;
        tdTitle.appendChild(descDiv);
      }

      const tdPriority = document.createElement('td');
      const badge = document.createElement('span');
      badge.className = 'badge text-bg-secondary';
      badge.textContent = task.priority;
      tdPriority.appendChild(badge);

      const tdStatus = document.createElement('td');
      const select = document.createElement('select');
      select.className = 'form-select form-select-sm input-dark status-select';
      select.dataset.id = String(task.id);
      select.setAttribute('aria-label', `Status for ${task.title}`);
      for (const s of STATUSES) {
        const opt = document.createElement('option');
        opt.value = s;
        opt.textContent = s;
        opt.selected = s === task.status;
        select.appendChild(opt);
      }
      tdStatus.appendChild(select);

      const tdActions = document.createElement('td');
      const wrap = document.createElement('div');
      wrap.className = 'd-flex gap-2';

      const editBtn = document.createElement('button');
      editBtn.type = 'button';
      editBtn.className = 'btn btn-sm btn-outline-info edit-btn';
      editBtn.dataset.id = String(task.id);
      editBtn.textContent = 'Edit';

      const delBtn = document.createElement('button');
      delBtn.type = 'button';
      delBtn.className = 'btn btn-sm btn-outline-danger delete-btn';
      delBtn.dataset.id = String(task.id);
      delBtn.dataset.title = task.title;
      delBtn.textContent = 'Delete';

      wrap.append(editBtn, delBtn);
      tdActions.appendChild(wrap);
      tr.append(th, tdTitle, tdPriority, tdStatus, tdActions);
      tbody.appendChild(tr);
    }
  }

  async function loadTasks() {
    const params = new URLSearchParams({
      q: searchInput.value.trim(),
      status: statusFilter.value,
      priority: priorityFilter.value,
    });
    const res = await fetch(`/api/tasks?${params}`);
    const data = await res.json();
    renderRows(data.tasks || []);
    updateStats(data.stats);
  }

  document.getElementById('new-task-btn').addEventListener('click', () => {
    dialogTitle.textContent = 'New Task';
    taskForm.reset();
    taskIdInput.value = '';
    taskPriorityInput.value = 'Medium';
    formError.hidden = true;
    taskDialog.showModal();
  });

  document.getElementById('cancel-dialog-btn').addEventListener('click', () => taskDialog.close(''));
  taskDialog.addEventListener('close', () => { taskDialog.returnValue = ''; });

  taskForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = taskTitleInput.value.trim();
    if (!title) {
      formError.textContent = 'Title is required.';
      formError.hidden = false;
      taskTitleInput.focus();
      return;
    }

    const id = taskIdInput.value;
    const res = await fetch(id ? `/api/tasks/${id}` : '/api/tasks', {
      method: id ? 'PUT' : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        title,
        description: taskDescInput.value.trim(),
        status: taskStatusInput.value,
        priority: taskPriorityInput.value,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      formError.textContent = data.error || 'Could not save task.';
      formError.hidden = false;
      return;
    }
    taskDialog.close('saved');
    await loadTasks();
    notify(id ? `Task #${id} updated.` : `Task #${data.task.id} created.`);
  });

  filterForm.addEventListener('submit', (e) => {
    e.preventDefault();
    loadTasks();
  });

  document.getElementById('reset-btn').addEventListener('click', () => {
    filterForm.reset();
    loadTasks();
  });

  tbody.addEventListener('click', async (e) => {
    const editBtn = e.target.closest('.edit-btn');
    if (editBtn) {
      const res = await fetch(`/api/tasks/${editBtn.dataset.id}`);
      const { task } = await res.json();
      dialogTitle.textContent = `Edit Task #${task.id}`;
      taskIdInput.value = String(task.id);
      taskTitleInput.value = task.title;
      taskDescInput.value = task.description;
      taskStatusInput.value = task.status;
      taskPriorityInput.value = task.priority;
      formError.hidden = true;
      taskDialog.showModal();
      return;
    }

    const delBtn = e.target.closest('.delete-btn');
    if (delBtn) {
      deleteId = delBtn.dataset.id;
      deleteTaskName.textContent = delBtn.dataset.title || `#${deleteId}`;
      deleteDialog.showModal();
    }
  });

  tbody.addEventListener('change', async (e) => {
    const select = e.target.closest('.status-select');
    if (!select) return;
    const res = await fetch(`/api/tasks/${select.dataset.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ status: select.value }),
    });
    const data = await res.json();
    updateStats(data.stats);
    notify(`Task #${select.dataset.id} marked ${select.value}.`);
  });

  deleteDialog.addEventListener('close', async () => {
    const choice = deleteDialog.returnValue;
    deleteDialog.returnValue = '';
    if (choice !== 'confirm' || !deleteId) return;
    await fetch(`/api/tasks/${deleteId}`, { method: 'DELETE' });
    notify(`Task #${deleteId} deleted.`);
    deleteId = null;
    await loadTasks();
  });
})();
