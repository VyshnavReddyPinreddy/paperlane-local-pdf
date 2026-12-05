
'use strict';

/*
  Paperlane Workspace UI
  - File preview gallery
  - Merge PDF drag ordering
  - JPG to PDF image ordering
  - Tool information
  - Clean navigation
  - Scan to PDF removed from visible toolkit

  Loaded after app.js.
*/

(() => {
  // ------------------------------------------
  // Remove Scan to PDF from the frontend
  // ------------------------------------------

  categories.forEach(category => {
    category.items = category.items.filter(
      item => item[0] !== 'scan-pdf'
    );
  });

  delete tools['scan-pdf'];
  imageTools.delete('scan-pdf');
  delete acceptMap['scan-pdf'];

  const baseToolOptions = toolOptions;
  const baseRenderFiles = renderFiles;
  const baseOpenTool = openTool;
  const baseGoHome = goHome;

  let cache = new WeakMap();
  let queue = [];
  let active = 0;
  let generation = 0;
  let dragging = -1;

  // ------------------------------------------
  // Tool information
  // ------------------------------------------

  const toolInfo = {
    merge:
      'Add two or more PDFs and drag their previews to choose the merge order.',

    organize:
      'Add PDFs, then drag pages to reorder them. You can also rotate or remove individual pages.',

    'word-pdf':
      'Select Word documents to convert into PDFs using an available local conversion engine.',

    'powerpoint-pdf':
      'Select PowerPoint presentations to convert into PDFs.',

    'excel-pdf':
      'Select Excel spreadsheets to export as PDFs.',

    'html-pdf':
      'Select HTML files to render as PDFs.'
  };

  const actionLabels = {
    merge:'Merge PDFs',
    split:'Split PDF',
    remove:'Remove Pages',
    extract:'Extract Pages',
    'pdf-text':'Extract Text',
    'remove-metadata':'Remove Metadata',
    redact:'Redact PDF',
    crop:'Crop PDF',
    organize:'Organize PDF',
    compress:'Compress PDF',
    'jpg-pdf':'Create PDF',
    'word-pdf':'Convert to PDF',
    'powerpoint-pdf':'Convert to PDF',
    'excel-pdf':'Convert to PDF',
    'html-pdf':'Convert to PDF',
    'pdf-jpg':'Convert to JPG',
    rotate:'Rotate PDF',
    'page-numbers':'Add Page Numbers',
    watermark:'Add Watermark',
    unlock:'Unlock PDF',
    protect:'Protect PDF'
  };

  // Both tools support dragging file cards.
  function canReorder() {
    return state.tool === 'merge' ||
           state.tool === 'jpg-pdf';
  }

  function resetSession() {
    generation++;
    cache = new WeakMap();
    queue = [];
    dragging = -1;
  }

  function infoBox(text) {
    return `
      <div class="setting-note tool-information">
        ${escapeHtml(text)}
      </div>
    `;
  }

  // ------------------------------------------
  // Tool settings
  // ------------------------------------------

  toolOptions = function(id) {
    if(toolInfo[id]) {
      return infoBox(toolInfo[id]);
    }

    const html = baseToolOptions(id);
    const wrapper = document.createElement('div');

    wrapper.innerHTML = html;

    // Keep source-password settings for
    // single-PDF tools only.
    const multiplePdf =
      pdfTools.has(id) &&
      !singleFileTools.has(id);

    if(multiplePdf) {
      const group = wrapper
        .querySelector('input[name="password"]')
        ?.closest('.setting-group');

      if(group) {
        const previous = group.previousElementSibling;

        if(previous?.classList.contains('setting-divider')) {
          previous.remove();
        }

        group.remove();
      }
    }

    // JPG to PDF retains its existing
    // page-size and margin settings.
    if(id === 'jpg-pdf') {
      const note = document.createElement('div');
      note.className = 'setting-note tool-information';
      note.textContent =
        'Drag the image previews to arrange the PDF page order.';

      wrapper.append(note);
    }

    const result = wrapper.innerHTML.trim();

    return result || infoBox(
      'Select files and process them using this tool.'
    );
  };

  function syncSettings() {
    const panel = document.querySelector(
      '.right-rail .settings-panel'
    );

    if(panel)panel.hidden = false;
  }

  // ------------------------------------------
  // Tool navigation
  // ------------------------------------------

  openTool = function(id) {
    if(!tools[id])return;

    resetSession();
    baseOpenTool(id);
    syncSettings();

    const label = document.getElementById('runLabel');

    if(label && actionLabels[id]) {
      label.textContent = actionLabels[id];
    }
  };

  goHome = function() {
    resetSession();
    baseGoHome();

    state.files = [];
    state.pages = [];
    state.removed = new Set();

    state.totalPages = 0;
    state.nextStart = 0;
    state.pendingFileStart = null;
    state.previewComplete = false;
    state.previewBusy = false;

    document.getElementById('fileList')
      .replaceChildren();

    document.getElementById('thumbGrid')
      .replaceChildren();

    document.getElementById('fileInput').value = '';
    document.getElementById('folderInput').value = '';
  };

  // ------------------------------------------
  // Preview generation
  // ------------------------------------------

  const isPdf = file =>
    /\.pdf$/i.test(file.name);

  const isImage = file =>
    /\.(jpe?g|png|webp|bmp|tiff?)$/i.test(
      file.name
    );

  function getPreview(file) {
    let entry = cache.get(file);

    if(entry)return entry;

    entry = {
      status:'loading',
      src:null
    };

    cache.set(file,entry);

    if(isPdf(file) || isImage(file)) {
      queue.push({
        file,
        entry,
        session:generation
      });

      pump();
    } else {
      entry.status = 'unavailable';
    }

    return entry;
  }

  function pump() {
    while(active < 2 && queue.length) {
      const job = queue.shift();

      if(job.session !== generation)continue;

      active++;

      (async () => {
        try {
          if(isPdf(job.file)) {
            const form = new FormData();

            form.append(
              'files',
              job.file,
              job.file.name
            );

            form.append('start','0');
            form.append('count','1');

            const password = singleFileTools.has(state.tool)
              ? (
                  document.querySelector(
                    '#settingsForm input[name="password"]'
                  )?.value || ''
                )
              : '';

            form.append('password',password);

            const response = await fetch(
              '/api/inspect',
              {
                method:'POST',
                headers:{
                  'X-Paperlane-Local':'1'
                },
                body:form
              }
            );

            const result = await response.json();

            if(
              !response.ok ||
              !result.ok ||
              !result.images?.[0]?.src
            ) {
              throw new Error(
                result.error || 'Preview unavailable'
              );
            }

            job.entry.src = result.images[0].src;

          } else if(isImage(job.file)) {
            job.entry.src = await new Promise(
              (resolve,reject) => {
                const reader = new FileReader();

                reader.onload = () =>
                  resolve(reader.result);

                reader.onerror = () =>
                  reject(new Error('Image could not be read'));

                reader.readAsDataURL(job.file);
              }
            );
          }

          job.entry.status = job.entry.src
            ? 'ready'
            : 'unavailable';

        } catch {
          job.entry.status = 'unavailable';

        } finally {
          active--;

          if(
            job.session === generation &&
            state.files.includes(job.file)
          ) {
            updatePreview(job.file,job.entry);
          }

          pump();
        }
      })();
    }
  }

  function updatePreview(file,entry) {
    document.querySelectorAll(
      '#fileList .file-card'
    ).forEach(card => {
      const index = Number(card.dataset.index);

      if(state.files[index] !== file)return;

      const frame = card.querySelector(
        '.file-card-preview'
      );

      if(!frame)return;

      frame.replaceChildren();

      if(entry.src) {
        const img = document.createElement('img');

        img.src = entry.src;
        img.alt = `Preview of ${file.name}`;
        img.loading = 'lazy';

        frame.append(img);

      } else {
        frame.textContent = 'Preview unavailable';
      }
    });
  }

  // ------------------------------------------
  // Selected file cards
  // ------------------------------------------

  renderFiles = function() {
    baseRenderFiles();

    const list = document.getElementById('fileList');
    list.classList.add('file-gallery');

    if(!state.files.length) {
      list.innerHTML = `
        <div class="gallery-empty">
          Selected files will appear here.
        </div>
      `;
      return;
    }

    const reorderable = canReorder();

    list.innerHTML = state.files.map((file,i) => {
      const preview = getPreview(file);

      let thumbnail;

      if(preview.src) {
        thumbnail = `
          <img
            src="${preview.src}"
            alt="Preview of ${escapeHtml(file.name)}"
            loading="lazy">
        `;
      } else if(preview.status === 'loading') {
        thumbnail = '<span>Loading preview…</span>';
      } else {
        thumbnail = '<span>Document</span>';
      }

      return `
        <article
          class="file-card"
          data-index="${i}"
          ${reorderable ? 'draggable="true"' : ''}>

          <div class="file-card-preview">
            ${thumbnail}
          </div>

          <div class="file-card-info">
            <div
              class="file-card-name"
              title="${escapeHtml(file.name)}">
              ${escapeHtml(file.name)}
            </div>

            <div class="file-card-meta">
              ${reorderable ? `#${i+1} · ` : ''}
              ${formatSize(file.size)}
            </div>
          </div>

          <button
            type="button"
            class="file-card-remove"
            data-remove-file="${i}"
            aria-label="Remove ${escapeHtml(file.name)}"
            title="Remove file">×</button>

        </article>
      `;
    }).join('');
  };

  function removeFile(index) {
    if(state.previewBusy) {
      return showError(
        'Wait for page previews to finish loading.'
      );
    }

    if(
      !Number.isInteger(index) ||
      index < 0 ||
      index >= state.files.length
    )return;

    state.files.splice(index,1);

    if(state.tool === 'organize') {
      state.pages = state.pages
        .filter(p => p.file !== index)
        .map(p => ({
          ...p,
          file:p.file > index
            ? p.file-1
            : p.file
        }));

      state.totalPages = state.pages.length;
      state.nextStart = state.pages.length;

      renderPages();

    } else if(previewTools.has(state.tool)) {
      state.removed.clear();
      resetOrganizer();
    }

    renderFiles();
  }

  // ------------------------------------------
  // Event handlers
  // ------------------------------------------

  document.addEventListener('DOMContentLoaded',() => {
    // Keep existing layout: upload and
    // settings in the right column.
    const columns = document.querySelector(
      '.work-columns'
    );

    let rail = columns.querySelector('.right-rail');

    if(!rail) {
      rail = document.createElement('div');
      rail.className = 'right-rail';

      rail.append(
        document.getElementById('dropZone'),
        columns.querySelector('.settings-panel')
      );

      columns.append(rail);
    }

    syncSettings();

    const list = document.getElementById('fileList');

    list.addEventListener('click',event => {
      const button = event.target.closest(
        '[data-remove-file]'
      );

      if(button) {
        removeFile(Number(button.dataset.removeFile));
      }
    });

    // Drag begins for Merge PDF or JPG to PDF.
    list.addEventListener('dragstart',event => {
      const card = event.target.closest('.file-card');

      if(!card || !canReorder())return;

      dragging = Number(card.dataset.index);

      card.classList.add('is-dragging');

      event.dataTransfer.effectAllowed = 'move';

      event.dataTransfer.setData(
        'text/plain',
        String(dragging)
      );
    });

    list.addEventListener('dragover',event => {
      const card = event.target.closest('.file-card');

      if(
        !card ||
        !canReorder() ||
        dragging < 0
      )return;

      event.preventDefault();
      event.dataTransfer.dropEffect = 'move';

      list.querySelectorAll(
        '.drop-target'
      ).forEach(element => {
        element.classList.remove('drop-target');
      });

      card.classList.add('drop-target');
    });

    // Reorder actual input files.
    // app.js sends files in state.files order.
    list.addEventListener('drop',event => {
      const card = event.target.closest('.file-card');

      if(
        !card ||
        !canReorder() ||
        dragging < 0
      )return;

      event.preventDefault();

      const target = Number(card.dataset.index);

      if(
        target >= 0 &&
        target < state.files.length &&
        target !== dragging
      ) {
        const [file] = state.files.splice(
          dragging,
          1
        );

        state.files.splice(target,0,file);
      }

      dragging = -1;
      renderFiles();
    });

    list.addEventListener('dragend',() => {
      dragging = -1;

      list.querySelectorAll(
        '.is-dragging,.drop-target'
      ).forEach(element => {
        element.classList.remove(
          'is-dragging',
          'drop-target'
        );
      });
    });
  });
})();
