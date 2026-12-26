const form = document.querySelector('#ask-form');
const input = document.querySelector('#question');
const messages = document.querySelector('#messages');
const welcome = document.querySelector('#welcome');
const send = document.querySelector('#send');
const documentInput = document.querySelector('#document-input');
const uploadStatus = document.querySelector('#upload-status');

function renderDocuments(documents = []) {
  const list = document.querySelector('#document-list');
  document.querySelector('#document-count').textContent = String(documents.length);
  list.replaceChildren();
  if (!documents.length) {
    const empty = document.createElement('div');
    empty.className = 'document-empty';
    empty.textContent = 'Add PDF, TXT, or Markdown files';
    list.append(empty);
    return;
  }
  documents.forEach((doc) => {
    const item = document.createElement('div');
    item.className = 'document-item';
    const ext = doc.name.split('.').pop().toUpperCase().slice(0, 3);
    const icon = document.createElement('span');
    icon.className = 'document-file-icon';
    icon.textContent = ext || 'DOC';
    const meta = document.createElement('div');
    meta.className = 'document-meta';
    const name = document.createElement('div');
    name.className = 'document-name';
    name.title = doc.name;
    name.textContent = doc.name;
    const chunks = document.createElement('div');
    chunks.className = 'document-chunks';
    chunks.textContent = `${doc.chunks} chunks · ready for questions`;
    meta.append(name, chunks);
    item.append(icon, meta);
    list.append(item);
  });
}

async function loadDocuments() {
  try {
    const response = await fetch('/api/documents');
    const data = await response.json();
    if (response.ok) renderDocuments(data.documents);
  } catch (_) {
    // The upload action reports connection errors when the user needs them.
  }
}

async function uploadDocuments(files) {
  if (!files.length) return;
  const formData = new FormData();
  [...files].forEach((file) => formData.append('files', file));
  const button = document.querySelector('#upload-button');
  button.disabled = true;
  uploadStatus.textContent = 'Belgeler ekleniyor ve aranabilir hale getiriliyor…';
  try {
    const response = await fetch('/api/documents', { method: 'POST', body: formData });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Could not add documents.');
    renderDocuments(data.documents);
    const total = data.added.length;
    uploadStatus.textContent = `${total} document${total === 1 ? '' : 's'} added. Ready for questions.`;
  } catch (error) {
    uploadStatus.textContent = error.message || 'A connection error occurred while uploading.';
  } finally {
    button.disabled = false;
    documentInput.value = '';
  }
}

function addUser(text) {
  const row = document.createElement('div');
  row.className = 'message user-message';
  const bubble = document.createElement('div');
  bubble.className = 'user-bubble';
  bubble.textContent = text;
  row.append(bubble);
  messages.append(row);
}

function addPending() {
  const row = document.createElement('div');
  row.className = 'message assistant-row';
  row.innerHTML = '<div class="assistant-mark">✳</div><div class="typing" aria-label="Preparing an answer"><span></span><span></span><span></span></div>';
  messages.append(row);
  return row;
}

function addAnswer(answer, sources = []) {
  const row = document.createElement('div');
  row.className = 'message assistant-row';
  const mark = document.createElement('div');
  mark.className = 'assistant-mark';
  mark.textContent = '✳';
  const content = document.createElement('div');
  content.className = 'answer';
  const paragraph = document.createElement('p');
  paragraph.textContent = answer || 'Could not generate an answer.';
  content.append(paragraph);
  if (sources.length) {
    const list = document.createElement('div');
    list.className = 'sources';
    const label = document.createElement('span');
    label.className = 'sources-label';
    label.textContent = 'Sources';
    list.append(label);
    sources.forEach((source) => {
      const chip = document.createElement(source.url ? 'a' : 'span');
      chip.className = 'source-chip';
      chip.textContent = source.title || source.url || 'Source';
      if (source.url) { chip.href = source.url; chip.target = '_blank'; chip.rel = 'noopener noreferrer'; }
      list.append(chip);
    });
    content.append(list);
  }
  row.append(mark, content);
  messages.append(row);
}

async function ask(question) {
  const text = question.trim();
  if (!text || send.disabled) return;
  welcome.hidden = true;
  addUser(text);
  input.value = '';
  input.style.height = 'auto';
  send.disabled = true;
  const pending = addPending();
  messages.scrollIntoView({ behavior: 'smooth', block: 'end' });
  try {
    const response = await fetch('/api/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: text }) });
    const data = await response.json();
    pending.remove();
    if (!response.ok) throw new Error(data.error || 'The request failed.');
    addAnswer(data.answer, data.sources);
  } catch (error) {
    pending.remove();
    addAnswer(error.message || 'A connection error occurred.');
  } finally {
    send.disabled = false;
    input.focus();
    messages.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }
}

form.addEventListener('submit', (event) => { event.preventDefault(); ask(input.value); });
input.addEventListener('input', () => { input.style.height = 'auto'; input.style.height = `${Math.min(input.scrollHeight, 150)}px`; });
input.addEventListener('keydown', (event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); form.requestSubmit(); } });
document.querySelectorAll('.suggestion').forEach((button) => button.addEventListener('click', () => ask(button.dataset.question)));
document.querySelector('#upload-button').addEventListener('click', () => documentInput.click());
document.querySelector('#top-upload').addEventListener('click', () => documentInput.click());
documentInput.addEventListener('change', () => uploadDocuments(documentInput.files));
loadDocuments();
