
'use strict';

const icons = {
  merge:'<path d="M8 3H5a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-3"/><path d="M9 7h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z"/><path d="M11 14h6m-3-3v6"/>',
  split:'<circle cx="6" cy="6" r="2"/><circle cx="6" cy="18" r="2"/><path d="M8 8l11 11M14 12l5-5M8 16l3-3"/>',
  remove:'<path d="M7 3h7l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/><path d="M14 3v5h4M9 12l6 6M15 12l-6 6"/>',
  crop:'<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 2v5H2M15 22v-5h7"/>',
  text:'<path d="M5 4h14M12 4v16M7 20h10M8 9h8"/>',
  extract:'<rect x="4" y="4" width="11" height="15" rx="2"/><path d="M9 9h11v12H9M12 14h5M14.5 11.5v5"/>',
  organize:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 17.5h7M17.5 14v7"/>',
  scan:'<path d="M4 8V5a2 2 0 0 1 2-2h3M15 3h3a2 2 0 0 1 2 2v3M20 16v3a2 2 0 0 1-2 2h-3M9 21H6a2 2 0 0 1-2-2v-3M3 12h18M8 16h8"/>',
  compress:'<path d="m8 3 0 5-5 0M16 3v5h5M3 8l6-6M21 8l-6-6M8 21v-5H3M16 21v-5h5M3 16l6 6m12-6-6 6"/>',
  image:'<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9" r="2"/><path d="m4 18 6-6 4 4 3-3 4 4"/>',
  word:'<path d="M7 3h9l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Z"/><path d="M16 3v5h4M8.5 12l1.5 5 2-4 2 4 1.5-5"/>',
  presentation:'<path d="M3 3h18v12H3zM12 15v6m-5 0h10M7 7h4v4H7zM14 8h4M14 11h4"/>',
  spreadsheet:'<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M10 4v16M3 15h18"/>',
  html:'<rect x="4" y="3" width="16" height="18" rx="2"/><path d="m10 9-3 3 3 3m4-6 3 3-3 3"/>',
  rotate:'<path d="M21 12a9 9 0 1 1-2.3-6M21 3v6h-6"/><path d="M9 9h5v6H9z"/>',
  numbers:'<path d="M4 5h7M4 11h7M4 17h7M16 5h4v5h-4V5Zm0 8h4v5h-4v-5Z"/>',
  watermark:'<path d="M4 19h16M7 15l3-10h4l3 10M8 12h8M3 22l18-18"/>',
  unlock:'<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.7-1.5"/><circle cx="12" cy="16" r="1"/>',
  metadata:'<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3M15 15l4 4m0-4-4 4"/>',
  protect:'<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4M12 15v2"/>',
};

const svg = name => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icons[name]||icons.word}</svg>`;

const categories = [
  {name:'Organize PDF', slug:'organize', color:'blue', items:[
    ['merge','Merge PDF','Combine several PDFs into a single file.','merge'],
    ['split','Split PDF','Separate PDF pages into new files.','split'],
    ['remove','Remove pages','Delete selected pages from a PDF.','remove'],
    ['extract','Extract pages','Save just the pages you need.','extract'],
    ['organize','Organize PDF','Reorder, rotate, or delete pages.','organize'],
    ['scan-pdf','Scan to PDF','Make a PDF from photos or scans.','scan']]},
  {name:'Optimize PDF', slug:'optimize', color:'green', items:[
    ['compress','Compress PDF','Reduce file size while keeping text.','compress']]},
  {name:'Convert to PDF', slug:'to-pdf', color:'amber', items:[
    ['jpg-pdf','JPG to PDF','Turn images into a PDF document.','image'],
    ['word-pdf','Word to PDF','Convert DOC and DOCX documents.','word'],
    ['powerpoint-pdf','PowerPoint to PDF','Convert presentations to PDF.','presentation'],
    ['excel-pdf','Excel to PDF','Convert spreadsheets to PDF.','spreadsheet'],
    ['html-pdf','HTML to PDF','Convert an HTML file to PDF.','html']]},
  {name:'Convert from PDF', slug:'from-pdf', color:'violet', items:[
    ['pdf-text','PDF to Text','Extract text and use OCR for scanned PDFs.','text'],
    ['pdf-jpg','PDF to JPG','Export each PDF page as a JPG.','image']]},
  {name:'Edit PDF', slug:'edit', color:'cyan', items:[
    ['crop','Crop PDF','Adjust the visible area of PDF pages.','crop'],
    ['rotate','Rotate PDF','Rotate all or selected pages.','rotate'],
    ['page-numbers','Add page numbers','Number PDF pages automatically.','numbers'],
    ['watermark','Add watermark','Place a text watermark on pages.','watermark']]},
  {name:'PDF Security', slug:'security', color:'rose', items:[
    ['unlock','Unlock PDF','Remove a password you know.','unlock'],
    ['protect','Protect PDF','Add AES-256 PDF password protection.','protect'],
    ['remove-metadata','Remove PDF Metadata','Remove document properties and XMP metadata.','metadata']]}
];

const tools = Object.fromEntries(categories.flatMap(c=>c.items.map(([id,title,description,icon]) => [id,{id,title,description,icon,category:c.name,color:c.color}])));
const pdfTools = new Set(['merge','split','remove','extract','organize','compress','pdf-jpg','pdf-text','crop','rotate','page-numbers','watermark','unlock','protect','remove-metadata']);
const officeTools = new Set(['word-pdf','powerpoint-pdf','excel-pdf','html-pdf']);
const imageTools = new Set(['jpg-pdf','scan-pdf']);
const acceptMap = {'word-pdf':'.doc,.docx,.odt,.rtf','powerpoint-pdf':'.ppt,.pptx,.odp','excel-pdf':'.xls,.xlsx,.ods,.csv','html-pdf':'.html,.htm','jpg-pdf':'image/jpeg,image/png,image/webp,image/bmp,image/tiff','scan-pdf':'image/jpeg,image/png,image/webp,image/bmp,image/tiff'};
const $ = id => document.getElementById(id);
const escapeHtml = value => String(value).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

let state = {tool:null,files:[],pages:[],totalPages:0,nextStart:0,officeAvailable:false,working:false,previewBusy:false,previewGeneration:0,previewComplete:false,pendingFileStart:null,dragIndex:null,latestDownload:null,removed:new Set()};

function renderDashboard(){
  $('categoryNav').innerHTML=categories.map((c,i)=>`<a class="category-link ${i===0?'active':''}" href="#cat-${c.slug}" data-category="${c.slug}">${c.name}</a>`).join('');
  $('toolSections').innerHTML=categories.map(c=>`<section class="tool-group" id="cat-${c.slug}" data-category-section="${c.slug}"><div class="group-heading"><h3>${c.name}</h3><span class="group-count">${c.items.length}</span><span class="group-line"></span></div><div class="cards-grid">${c.items.map(([id,title,desc,icon])=>`<button type="button" class="tool-card" data-tool="${id}"><span class="tool-icon ${c.color}">${svg(icon)}</span><strong>${title}</strong><span>${desc}</span></button>`).join('')}</div></section>`).join('');
  document.querySelectorAll('.tool-card').forEach(b=>b.addEventListener('click',()=>{location.hash='tool-'+b.dataset.tool; openTool(b.dataset.tool)}));
  document.querySelectorAll('.category-link').forEach(a=>a.addEventListener('click',()=>{
    document.querySelectorAll('.category-link').forEach(x=>x.classList.toggle('active',x===a));
  }));
}

function filterTools(){
  const q=$('toolSearch').value.toLowerCase().trim();
  let visible=0;
  document.querySelectorAll('.tool-group').forEach(section=>{
    let found=0;
    section.querySelectorAll('.tool-card').forEach(b=>{
      const t=tools[b.dataset.tool];
      const match=(!q || (t.title+' '+t.description+' '+t.category).toLowerCase().includes(q));
      b.hidden=!match;
      if(match)found++;
    });
    section.hidden=found===0;
    section.querySelector('.group-count').textContent=found;
    visible+=found;
  });
  $('visibleCount').textContent=visible;
  $('emptySearch').hidden=visible!==0;
}

function field(label,name,placeholder='',value='',hint='',type='text'){
  return `<div class="setting-group"><label for="s_${name}">${label}</label><input id="s_${name}" name="${name}" type="${type}" placeholder="${escapeHtml(placeholder)}" value="${escapeHtml(value)}">${hint?`<span class="setting-hint">${hint}</span>`:''}</div>`;
}

function number(label,name,value,min,max,hint=''){
  return `<div class="setting-group"><label for="s_${name}">${label}</label><input id="s_${name}" name="${name}" type="number" value="${value}" min="${min}" max="${max}">${hint?`<span class="setting-hint">${hint}</span>`:''}</div>`;
}

function selection(label,name,options,selected){
  return `<div class="setting-group"><label for="s_${name}">${label}</label><select id="s_${name}" name="${name}">${options.map(([v,n])=>`<option value="${v}" ${selected===v?'selected':''}>${n}</option>`).join('')}</select></div>`;
}

function check(label,name,checked){
  return `<div class="setting-group check-group"><label><input type="checkbox" name="${name}" ${checked?'checked':''}><span>${label}</span></label></div>`;
}

function when(name,val,html){
  return `<div data-when="${name}:${val}">${html}</div>`;
}

function toolOptions(id){
  let s='';
  switch(id){
    case 'merge':
      s='<div class="setting-note">Files will merge in the order shown. Use the arrows beside each file to rearrange them.</div>';
      break;
    case 'split':
      s=selection('Split method','mode',[['every','Every page'],['chunks','Every N pages'],['ranges','Custom page ranges']],'every')+when('mode','chunks',number('Pages per PDF','chunk',2,1,10000000))+when('mode','ranges',field('Page ranges','ranges','1-3, 4-7','', 'Each comma-separated group becomes a separate PDF.'));
      break;
    case 'remove':
      s=field('Pages to remove','ranges','2, 5-7','', 'Click the thumbnails below or enter page numbers, e.g. 1, 3-6. Crossed pages will be deleted.');
      break;
    case 'extract':
      s=field('Pages to extract','ranges','1-3, 5, 8-10','', 'Click the page previews or enter page numbers. Select at least one page.')+check('Save each comma-separated range as its own PDF','separate',false);
      break;
    case 'crop':
      s=selection('Apply crop to','crop_scope',[
        ['individual','Individual pages - different crop areas'],
        ['current','Current page'],
        ['ranges','Selected pages'],
        ['all','All pages']
      ],'individual')+
      when('crop_scope','ranges',
        field(
          'Page numbers',
          'crop_ranges',
          '1, 3-5',
          '',
          'Apply the same crop area to these pages.'
        )
      )+
      '<div class="setting-note">' +
      'Choose a page, then draw a rectangle around the area to keep. ' +
      'Cropping changes what is visible but does not securely erase hidden content.' +
      '</div>';
      break;
    case 'organize':
      s='<div class="setting-note">Add one or more PDFs. Every page appears below in a single grid. Drag pages between files to reorder, ↻ rotates individual pages and × deletes pages. Save to produce one combined PDF.</div>';
      break;
    case 'compress':
      s=selection('Compression level','level',[['lossless','Lossless — retain original quality'],['balanced','Balanced — optimize embedded images'],['strong','Strong — smaller embedded images']],'balanced')+'<div class="setting-note">Selectable text and vector graphics are preserved. PDFs with little image content may not shrink significantly. Results can occasionally be larger.</div>';
      break;
    case 'jpg-pdf':
      s=selection('Page size','size',[['a4','A4'],['letter','US Letter'],['original','Match image dimensions']],'a4')+number('Margin (points)','margin',16,0,80);
      break;
    case 'scan-pdf':
      s=selection('Page size','size',[['a4','A4'],['letter','US Letter'],['original','Match image dimensions']],'a4')+selection('Image processing','effect',[['color','Keep original colors'],['grayscale','Grayscale'],['document','High contrast grayscale']],'document')+number('Margin (points)','margin',16,0,80)+'<div class="setting-note">Add photos or scanned image files, or use Take photo on a supported device. Physical scanner control is not included.</div>';
      break;
    case 'pdf-text':
      s=selection('Text extraction','text_mode',[
        ['ocr','Read all text, including text in images'],
        ['direct','Selectable PDF text only (faster)']
      ],'ocr')+
      selection('Save extracted text as','text_output',[
        ['clipboard','Copy to clipboard'],
        ['download','Download TXT file']
      ],'clipboard')+
      '<div class="setting-note">The first option recognizes visible English text on every page using OCR. The faster option extracts existing selectable text only; text inside images is not detected. Processing stays on your device.</div>';
      break;
    case 'pdf-jpg':
      s=selection('Export resolution','dpi',[['96','96 DPI — quick preview'],['150','150 DPI — balanced'],['200','200 DPI — higher detail'],['300','300 DPI — print quality']],'150')+'<div class="setting-note">Every page is exported as a JPG. Multiple images are downloaded together as a ZIP.</div>';
      break;
    case 'rotate':
      s=selection('Rotation mode','rotate_mode',[['individual','Rotate pages individually (recommended)'],['bulk','Bulk rotation']],'individual')+when('rotate_mode','bulk',selection('Rotation','angle',[['90','90° clockwise'],['180','180°'],['270','90° counter-clockwise']],'90')+selection('Apply to','scope',[['all','All pages'],['odd','Odd-numbered pages'],['even','Even-numbered pages'],['ranges','Selected pages']],'all')+when('scope','ranges',field('Page numbers','ranges','1, 3-6')));
      break;
    case 'page-numbers':
      s=selection('Position','position',[['bottom-center','Bottom center'],['bottom-left','Bottom left'],['bottom-right','Bottom right'],['top-center','Top center'],['top-left','Top left'],['top-right','Top right']],'bottom-center')+selection('Format','style',[['numeric','1, 2, 3…'],['full','Page 1 of 10']],'numeric')+number('Start numbering at','start',1,0,100000000)+number('Font size','fontsize',11,7,36);
      break;
    case 'watermark':
      s=field('Watermark text','text','CONFIDENTIAL','CONFIDENTIAL')+selection('Angle','angle',[['-45','Diagonal /'],['0','Horizontal'],['45','Diagonal \\'] ],'-45')+number('Font size','fontsize',48,9,140)+selection('Opacity','opacity',[['0.10','Very light (10%)'],['0.20','Light (20%)'],['0.35','Medium (35%)'],['0.55','Strong (55%)'],['0.80','Dark (80%)']],'0.20');
      break;
    case 'remove-metadata':
      s='<div class="setting-note">Remove standard document properties such as author, title, dates, and software information, plus the PDF\'s XMP metadata. The pages and their contents are kept. This does not erase annotations, attachments, document IDs, or all traces of identity.</div>';
      break;
    case 'unlock':
      s=field('Current PDF password','password','Enter your known password','','Only PDFs you are authorized to open can be unlocked.','password');
      break;
    case 'protect':
      s=field('New PDF opening password','user_password','Required','','Used to open the protected PDF.','password')+field('Owner password','owner_password','Recommended: different from opening password','','Keep this password to manage permissions later. If blank, the opening password is also used.','password')+check('Allow printing','allow_print',true)+check('Allow copying content','allow_copy',false)+check('Allow editing','allow_edit',false);
      break;
    default:
      if(officeTools.has(id)){
        s='<div class="setting-note">Conversion uses LibreOffice installed on your own computer. Your document will not be sent to an online conversion API.</div>';
      }
      break;
  }
  if(pdfTools.has(id) && id!=='unlock'){
    s+='<hr class="setting-divider">'+field('Source PDF password (if needed)','password','Leave empty unless protected','','For password-protected input PDFs. Use the same password for all selected files.','password');
  }
  return s;
}

function applyVisibility(){
  const form=$('settingsForm');
  form.querySelectorAll('[data-when]').forEach(node=>{
    const [name,val]=node.dataset.when.split(':');
    node.hidden=(form.elements[name]?.value !== val);
  });
}

const singleFileTools = new Set(['split','remove','extract','rotate','crop','pdf-text','remove-metadata']);
const previewTools = new Set(['organize','remove','extract','rotate','crop']);

function openTool(id){
  const t=tools[id];
  if(!t)return;
  state.previewGeneration++;
  state={...state,tool:id,files:[],pages:[],totalPages:0,nextStart:0,previewBusy:false,previewComplete:false,removed:new Set(),dragIndex:null,latestDownload:null};
  $('dashboard').hidden=true;
  $('workspace').hidden=false;
  $('workspaceCategory').textContent=t.category.toUpperCase();
  $('workspaceTitle').textContent=t.title;
  $('workspaceDesc').textContent=t.description;
  $('workspaceIcon').className=`active-icon ${t.color}`;
  $('workspaceIcon').innerHTML=svg(t.icon);
  $('settingsForm').innerHTML=toolOptions(id);
  $('settingsForm').addEventListener('change',applyVisibility);
  applyVisibility();
  const accept=acceptMap[id]||'.pdf';
  $('fileInput').accept=accept;
  $('folderInput').accept=accept;
  $('fileInput').multiple=!singleFileTools.has(id);
  $('acceptHint').textContent=singleFileTools.has(id)?'Choose exactly one PDF':imageTools.has(id)?'JPG, PNG, WebP, TIFF or BMP images':officeTools.has(id)?accept.replaceAll('.', '').toUpperCase().replaceAll(',',', '):'PDF files';
  $('cameraBtn').hidden=id!=='scan-pdf';
  $('addFolder').hidden=singleFileTools.has(id);
  $('addMore').hidden=singleFileTools.has(id);
  $('pageOrganizer').hidden=!previewTools.has(id);
  $('previewTitle').textContent=id==='crop'?'Select a page to crop':id==='organize'?'Arrange pages':id==='remove'?'Select pages to remove':id==='extract'?'Select pages to extract':id==='rotate'?'Rotate individual pages':'Preview pages';
  $('previewHint').textContent=id==='crop'?'Click a page thumbnail, then draw the crop area in the larger preview.':id==='organize'?'Drag to reorder; rotate or delete each page.':id==='remove'?'Click pages to mark or unmark them for removal.':id==='extract'?'Click pages to select them for extraction.':id==='rotate'?'Rotate pages using the controls below each preview.':'';
  $('restorePages').textContent=(id==='remove'||id==='extract')?'Clear selection':'Reset page changes';
  $('runLabel').textContent=id==='remove-metadata'?'Remove metadata':id==='crop'?'Crop PDF':id==='merge'?'Merge PDFs':id==='organize'?'Save organized PDF':id==='pdf-jpg'?'Convert to JPG':id==='remove'?'Remove selected pages':id==='extract'?'Extract pages':'Process files';
  $('officeNote').textContent=officeTools.has(id)?(state.officeAvailable?'LibreOffice available; local Office or browser fallback is also supported.':'Local Microsoft Office or Edge/Chromium can be used as a fallback.'):'Output saved through your browser.';
  $('alertBox').hidden=true;
  $('successBox').hidden=true;
  if(id==='extract')$('restorePages').textContent='Clear selection';
  resetTextResult();
  ensureMetadataPanel();
  if($('metadataPanel'))$('metadataPanel').hidden=true;
  state.cropRect=null;
  state.cropSharedRect=null;
  state.cropRects={};
  state.cropPage=0;
  state.cropLoading=false;

  ensureCropEditor();

  const cropEditor=$('cropEditor');
  if(cropEditor){
    cropEditor.hidden=id!=='crop'||!state.files.length;
  }

  renderFiles();
  window.scrollTo({top:0,behavior:'instant'});
}

function goHome(){
  state.previewGeneration++;
  state.tool=null;
  location.hash='tools';
  $('workspace').hidden=true;
  $('dashboard').hidden=false;
  window.scrollTo({top:0,behavior:'instant'});
}

function allowed(file){
  const ext='.'+(file.name.split('.').pop()||'').toLowerCase();
  const acceptable=imageTools.has(state.tool)?['.jpg','.jpeg','.png','.webp','.bmp','.tif','.tiff']:
    officeTools.has(state.tool)?acceptMap[state.tool].split(','):['.pdf'];
  return acceptable.includes(ext);
}

function addFiles(list){
  if(!state.tool||state.working)return;
  const all=Array.from(list).filter(f=>f instanceof File);
  const good=all.filter(allowed);
  if(state.tool==='pdf-text'&&good.length)resetTextResult();
  if(good.length!==all.length)showError(`${all.length-good.length} unsupported file(s) were skipped.`);
  else $('alertBox').hidden=true;
  if(singleFileTools.has(state.tool)){
    if(good.length>1){showError('This tool accepts one PDF only. Please select one file.');return;}
    if(!good.length)return;
    state.files=[good[0]];
    state.removed=new Set();
    resetOrganizer();
    loadPreview();
  }else if(state.tool==='organize'){
    const from=state.files.length;
    state.files.push(...good);
    if(good.length){
      if(state.previewBusy)state.pendingFileStart=state.pendingFileStart===null?from:Math.min(state.pendingFileStart,from);
      else loadPreview(from);
    }
  }else state.files.push(...good);
  $('successBox').hidden=true;
  renderFiles();
  if(state.tool==='remove-metadata')inspectMetadata();
}

function formatSize(bytes){
  if(!bytes)return'0 B';
  const units=['B','KB','MB','GB','TB'];
  const i=Math.min(Math.floor(Math.log(bytes)/Math.log(1024)),4);
  return (bytes/(1024**i)).toFixed(i===0?0:1)+' '+units[i];
}

function renderFiles(){
  const first=state.files[0];
  const summary=$('fileSummary');
  summary.hidden=!first;
  summary.textContent=first?`✓ Selected: ${first.name}${state.files.length>1?`  (+${state.files.length-1} more)`:''}`:'';
  $('dropZone').classList.toggle('has-files',!!first);
  $('fileCount').textContent=state.files.length;
  $('sizeCount').textContent=state.files.length?formatSize(state.files.reduce((s,f)=>s+f.size,0)):'';
  $('fileList').innerHTML=state.files.length?state.files.map((f,i)=>{
    const kind=imageTools.has(state.tool)?'image':officeTools.has(state.tool)?'office':'';
    const ext=(f.name.split('.').pop()||'PDF').toUpperCase().slice(0,4);
    return `<div class="file-entry"><div class="entry-icon ${kind}">${escapeHtml(ext)}</div><div class="entry-info"><b title="${escapeHtml(f.name)}">${escapeHtml(f.name)}</b><span>${formatSize(f.size)} · File ${i+1}</span></div><div class="entry-controls">${state.files.length>1&&state.tool!=='organize'?`<button type="button" class="icon-button" data-file="up:${i}" aria-label="Move file up" ${i===0?'disabled':''}>↑</button><button type="button" class="icon-button" data-file="down:${i}" aria-label="Move file down" ${i===state.files.length-1?'disabled':''}>↓</button>`:''}<button type="button" class="icon-button remove" data-file="remove:${i}" aria-label="Remove file" title="Remove">×</button></div></div>`;
  }).join(''):'<div class="empty-files">Your files will appear here, in the order you selected them.</div>';
  document.querySelectorAll('[data-file]').forEach(b=>b.addEventListener('click',()=>{
    const [act,idx]=b.dataset.file.split(':');
    const i=+idx;
    if(state.previewBusy)return showError('Please let the page previews finish loading before changing the file list.');
    if(act==='remove'){
      state.files.splice(i,1);
      if(state.tool==='organize'){
        state.pages=state.pages.filter(p=>p.file!==i).map(p=>({...p,file:p.file>i?p.file-1:p.file}));
        state.totalPages=state.pages.length;
        state.nextStart=state.pages.length;
        renderPages();
      }else if(previewTools.has(state.tool)){
        resetOrganizer();
      }
    }
    if(act==='up'&&i>0)[state.files[i-1],state.files[i]]=[state.files[i],state.files[i-1]];
    if(act==='down'&&i<state.files.length-1)[state.files[i+1],state.files[i]]=[state.files[i],state.files[i+1]];
    renderFiles();
  }));
  if($('metadataPanel')){
    $('metadataPanel').hidden=state.tool!=='remove-metadata'||!state.files.length;
  }
  $('runButton').disabled=state.working||!state.files.length||(previewTools.has(state.tool)&&(!state.previewComplete||state.previewBusy))||(state.tool==='extract'&&(state.removed.size===0||!$('settingsForm').elements.ranges.validity.valid))||(state.tool==='crop'&&(
      state.cropLoading||
      (options().crop_scope==='individual'
        ?Object.keys(state.cropRects||{}).length===0
        :!state.cropRect)
    ));
}

function showError(message){
  $('alertBox').textContent=message;
  $('alertBox').hidden=false;
  $('successBox').hidden=true;
}

function options(){
  const data={};
  for(const el of $('settingsForm').elements){
    if(!el.name)continue;
    data[el.name]=el.type==='checkbox'?el.checked:el.value;
  }
  return data;
}

function setProgress(percent,message){
  const p=Math.max(0,Math.min(100,Math.floor(percent)));
  $('progressPercent').textContent=`${p}%`;
  $('progressFill').style.width=`${p}%`;
  $('progressMeter').setAttribute('aria-valuenow',String(p));
  if(message)$('loadingSubtitle').textContent=message;
}

let activeJobId=null;
let cancellationRequested=false;

async function requestCancellation(){
  if(!state.working||!activeJobId||cancellationRequested)return;
  cancellationRequested=true;
  const button=$('cancelOperationButton');
  button.disabled=true;
  $('loadingTitle').textContent='Cancelling operation...';
  $('loadingSubtitle').textContent='Stopping safely. The current page may finish first.';
  try{
    const response=await fetch(`/api/cancel/${activeJobId}`,{
      method:'POST',
      headers:{'X-Paperlane-Local':'1'},
      cache:'no-store'
    });
    if(!response.ok)throw new Error('Cancellation request failed.');
  }catch(error){
    cancellationRequested=false;
    button.disabled=false;
    $('loadingTitle').textContent='Still processing';
    $('loadingSubtitle').textContent='Could not cancel. Click X to retry.';
  }
}

function toggleLoading(show,title,subtitle){
  state.working=show;
  $('loadingOverlay').hidden=!show;
  $('loadingTitle').textContent=title||'Processing your files…';
  $('loadingSubtitle').textContent=subtitle||'Working entirely on your computer.';
  if(show)setProgress(0,'Preparing files…');
  $('cancelOperationButton').disabled=false;
  renderFiles();
}

function sendJob(tool,data,jobId,onUpload){
  return new Promise((resolve,reject)=>{
    const xhr=new XMLHttpRequest();
    xhr.open('POST',`/api/run/${tool}`);
    xhr.setRequestHeader('X-Paperlane-Local','1');
    xhr.setRequestHeader('X-Paperlane-Job',jobId);
    xhr.upload.onprogress=e=>{
      if(e.lengthComputable)onUpload(e.loaded/e.total);
    };
    xhr.upload.onload=()=>onUpload(1);
    xhr.onload=()=>{
      let result={};
      try{result=JSON.parse(xhr.responseText);}catch{}
      if(xhr.status<200||xhr.status>=300||!result.ok){
        reject(new Error(result.error||`Processing failed (HTTP ${xhr.status}).`));
      }else resolve(result);
    };
    xhr.onerror=()=>reject(new Error('Could not connect to the local Paperlane server.'));
    xhr.send(data);
  });
}

async function run(){
  if(!state.tool||!state.files.length||state.working)return;
  if(singleFileTools.has(state.tool)&&state.files.length!==1){
    showError('Choose exactly one PDF.');
    return;
  }
  if(state.tool==='merge'&&state.files.length<2){
    showError('Choose at least two PDFs to merge.');
    return;
  }
  const data=new FormData();
  for(const file of state.files)data.append('files',file,file.name);
  const opts=options();
  if(state.tool==='pdf-text')resetTextResult();
  if(state.tool==='organize'){
    if(state.previewBusy||!state.previewComplete){
      showError('Wait until all page previews have finished loading.');
      return;
    }
    opts.pages=state.pages.map(p=>({file:p.file,i:p.i,rot:p.rot}));
    if(!opts.pages.length){
      showError('Keep at least one page in the document.');
      return;
    }
  }
  if(state.tool==='rotate'&&opts.rotate_mode==='individual'){
    if(state.previewBusy||!state.previewComplete){
      showError('Wait until all page previews have finished loading.');
      return;
    }
    if(state.files.length!==1){
      showError('Individual rotation accepts one PDF at a time.');
      return;
    }
    opts.page_rotations=state.pages.map(p=>p.rot);
  }
  if(state.tool==='remove'){
    if(!String(opts.ranges||'').trim()){
      showError('Select at least one page to remove.');
      return;
    }
    try{
      parsePageNumbers(opts.ranges,state.totalPages||Infinity);
    }catch(ex){
      showError(ex.message);
      return;
    }
  }
  if(state.tool==='extract'){
    if(!String(opts.ranges||'').trim()){
      showError('Select at least one page to extract.');
      return;
    }

    try{
      parsePageNumbers(opts.ranges,state.totalPages||Infinity);
    }catch(ex){
      showError(ex.message);
      return;
    }
  }

  if(state.tool==='crop'){
    if(state.previewBusy||!state.previewComplete){
      showError('Wait for page previews to load.');
      return;
    }

    if(opts.crop_scope==='individual'){
      const entries=Object.entries(state.cropRects||{});

      if(!entries.length){
        showError('Draw crop areas on at least one page.');
        return;
      }

      opts.crop_pages=entries.map(([page,rect])=>({
        page:Number(page),
        rect:[
          rect.x0,rect.y0,
          rect.x1,rect.y1
        ]
      }));

    }else{
      if(!state.cropRect){
        showError('Draw a crop rectangle first.');
        return;
      }

      if(opts.crop_scope==='ranges'){
        try{
          if(!String(opts.crop_ranges||'').trim()){
            throw new Error('Enter the pages to crop.');
          }

          parsePageNumbers(
            opts.crop_ranges,
            state.totalPages
          );
        }catch(error){
          showError(error.message);
          return;
        }
      }

      opts.crop_rect=[
        state.cropRect.x0,
        state.cropRect.y0,
        state.cropRect.x1,
        state.cropRect.y1
      ];

      opts.crop_page=state.cropPage;
    }
  }

  data.append('options',JSON.stringify(opts));
  toggleLoading(true,`Working on ${state.files.length} file${state.files.length===1?'':'s'}…`);
  $('alertBox').hidden=true;
  $('successBox').hidden=true;
  const bytes=crypto.getRandomValues(new Uint8Array(16));
  const jobId=Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
  activeJobId=jobId;
  cancellationRequested=false;
  let uploadComplete=false;
  let shown=0;
  const poll=setInterval(async()=>{
    if(!uploadComplete)return;
    try{
      const r=await fetch(`/api/progress/${jobId}`,{cache:'no-store'});
      if(!r.ok)return;
      const status=await r.json();
      const next=Math.max(shown,status.percent||0);
      if(next>shown&&!cancellationRequested){
        shown=next;
        setProgress(shown,status.message);
      }
    }catch{}
  },400);
  try{
    const result=await sendJob(state.tool,data,jobId,ratio=>{
      if(ratio<1){
        shown=Math.max(shown,Math.round(ratio*4));
        setProgress(shown,'Uploading to the local processing engine…');
      }else{
        uploadComplete=true;
        shown=Math.max(shown,5);
        setProgress(shown,'Files received locally; processing…');
      }
    });
    if(cancellationRequested)throw new Error('Operation cancelled.');
    setProgress(100,'File ready for download');
    state.latestDownload=result.download_url;
    if(state.tool==='pdf-text'){
      const textResponse=await fetch(result.download_url,{cache:'no-store'});
      if(!textResponse.ok)throw new Error('Could not load extracted text.');
      const extracted=await textResponse.text();
      showTextResult(extracted,result.download_url);
      $('successBox').hidden=false;
      if(opts.text_output==='clipboard'){
        try{
          await navigator.clipboard.writeText(extracted);
          $('successBox').textContent='Extracted text copied to clipboard. You can also download the TXT file below.';
        }catch(error){
          $('successBox').hidden=true;
          showError('Text extraction succeeded, but automatic clipboard access was denied. Use the Copy all button below.');
        }
      }else{
        const a=document.createElement('a');
        a.href=result.download_url;
        a.download=result.filename;
        document.body.append(a);
        a.click();
        a.remove();
        $('successBox').textContent='Extracted text is ready. Your TXT download has started. You can also copy it below.';
      }
      return;
    }
    const a=document.createElement('a');
    a.href=result.download_url;
    a.download=result.filename;
    document.body.append(a);
    a.click();
    a.remove();
    $('successBox').hidden=false;
    $('successBox').innerHTML=`Done. <strong>${escapeHtml(result.filename)}</strong> (${formatSize(result.bytes)}) is ready. <a id="againDownload" href="${escapeHtml(result.download_url)}">Download again</a>.`;
  }catch(err){
    if(cancellationRequested||/operation cancel(?:led|ed)/i.test(err.message||'')){
      $('alertBox').textContent='Operation cancelled. No completed output was downloaded.';
      $('alertBox').hidden=false;
      $('successBox').hidden=true;
    }else{
      showError(err.message||'Unexpected local processing error.');
    }
  }finally{
    clearInterval(poll);
    activeJobId=null;
    cancellationRequested=false;
    toggleLoading(false);
  }
}

function parsePageNumbers(text,n){
  const result=new Set();
  for(const segment of text.split(',')){
    const part=segment.trim();
    if(!part)throw new Error('Invalid empty page range.');
    const m=part.match(/^(\d+)\s*(?:-\s*(\d+))?$/);
    if(!m)throw new Error(`Invalid page range: ${part}`);
    const a=Number(m[1]);
    const b=Number(m[2]||m[1]);
    if(a<1||b<a||b>n)throw new Error(`Page range ${part} must be between 1 and ${n}.`);
    for(let i=a;i<=b;i++)result.add(i-1);
  }
  return result;
}

function selectedRanges(indices){
  const sorted=[...indices].sort((a,b)=>a-b).map(x=>x+1);
  if(!sorted.length)return '';
  const ranges=[];
  let a=sorted[0],b=a;
  for(const value of sorted.slice(1)){
    if(value===b+1)b=value;
    else{
      ranges.push(a===b?`${a}`:`${a}-${b}`);
      a=b=value;
    }
  }
  ranges.push(a===b?`${a}`:`${a}-${b}`);
  return ranges.join(', ');
}

function syncRemoveFromField(){
  if(state.tool!=='remove'&&state.tool!=='extract')return;

  const input=$('settingsForm').elements.ranges;

  try{
    const value=input.value.trim();

    state.removed=value
      ?parsePageNumbers(value,state.totalPages||Infinity)
      :new Set();

    input.setCustomValidity('');
    $('alertBox').hidden=true;

  }catch(err){
    input.setCustomValidity(err.message);
    renderFiles();
    return;
  }

  renderPages();
  renderFiles();
}

function resetOrganizer(){
  state.cropRect=null;
  state.cropSharedRect=null;
  state.cropRects={};
  state.cropPage=0;
  state.cropLoading=false;
  cropPreviewToken++;

  if($('cropEditor')){
    $('cropEditor').dataset.page='';
    $('cropLargeImage').removeAttribute('src');
    $('cropEditor').hidden=true;
  }

  state.previewGeneration++;
  state.pages=[];
  state.totalPages=0;
  state.nextStart=0;
  state.previewBusy=false;
  state.previewComplete=false;
  state.pendingFileStart=null;
  $('thumbGrid').innerHTML='';
  $('pageCount').textContent='';
  $('loadedPages').textContent='';
  renderPageFooter();
}

async function loadPreview(fromFile=0){
  if(!previewTools.has(state.tool)||!state.files.length||state.previewBusy)return;
  const gen=++state.previewGeneration;
  const files=state.files.slice();
  const mode=state.tool;
  state.previewBusy=true;
  state.previewComplete=false;
  renderFiles();
  try{
    for(let f=fromFile;f<files.length;f++){
      let start=0,total=Infinity;
      while(start<total){
        if(gen!==state.previewGeneration||mode!==state.tool)return;
        $('loadedPages').textContent=`Loading ${escapeHtml(files[f].name)} — ${start} pages…`;
        const form=new FormData();
        form.append('files',files[f],files[f].name);
        form.append('start',String(start));
        form.append('count','36');
        form.append('password',options().password||'');
        const res=await fetch('/api/inspect',{
          method:'POST',
          headers:{'X-Paperlane-Local':'1'},
          body:form
        });
        const data=await res.json();
        if(!res.ok||!data.ok)throw new Error(data.error||'Could not preview PDF pages.');
        if(gen!==state.previewGeneration||mode!==state.tool)return;
        total=data.total;
        if(!data.images.length)break;
        state.pages.push(...data.images.map(item=>({...item,file:f,rot:0})));
        state.nextStart=state.pages.length;
        state.totalPages=mode==='organize'?state.pages.length:total;
        start+=data.images.length;
        renderPages();
        await new Promise(resolve=>setTimeout(resolve,0));
      }
    }
    if(gen===state.previewGeneration){
      state.previewComplete=true;
      state.totalPages=state.pages.length;
      renderPages();
      $('alertBox').hidden=true;
    }
  }catch(err){
    if(gen===state.previewGeneration)showError(err.message||'Could not load previews.');
  }finally{
    if(gen===state.previewGeneration){
      state.previewBusy=false;
      renderPageFooter();
      renderFiles();
      if(state.pendingFileStart!==null){
        const next=state.pendingFileStart;
        state.pendingFileStart=null;
        loadPreview(next);
      }
    }
  }
}

function renderPageFooter(){
  $('pageCount').textContent=state.totalPages?`(${state.totalPages} pages)`:'';
  $('loadedPages').textContent=state.previewBusy?`Loading previews… ${state.nextStart} pages ready`:state.totalPages?`${state.pages.length} pages ready`:'';
  $('loadMore').hidden=true;
  $('loadAll').hidden=true;
}

// LIVE PDF ROTATION PREVIEW
// The transform is applied to the PDF page image itself.
function renderPages(){
  $('thumbGrid').innerHTML=state.pages.map((p,i)=>{
    const selectable=state.tool==='remove'||state.tool==='extract';
    const marked=selectable&&state.removed.has(p.i);
    const name=state.files[p.file]?.name||'PDF';

    const source=state.tool==='organize'
      ? `<span class="page-source" title="${escapeHtml(name)}">${escapeHtml(name)}</span>`
      : '';

    const isRotate=state.tool==='rotate';
    const angle=((p.rot%360)+360)%360;

    const direction=angle===90?'90° clockwise':
                    angle===270?'90° anticlockwise':
                    angle===180?'180°':
                    'Original orientation';

    const actions=isRotate
      ? `<div class="tile-actions">
          <button type="button" data-page-action="ccw:${i}"
            title="Rotate anticlockwise"
            aria-label="Rotate page ${p.i+1} anticlockwise">↶</button>
          <button type="button" data-page-action="cw:${i}"
            title="Rotate clockwise"
            aria-label="Rotate page ${p.i+1} clockwise">↷</button>
        </div>`
      : state.tool==='organize'
      ? `<div class="tile-actions">
          <button type="button" data-page-action="rotate:${i}"
            title="Rotate clockwise">↻</button>
          <button type="button" data-page-action="delete:${i}"
            title="Delete page">×</button>
        </div>`
      : '';

    const status=isRotate
      ? `<div class="rotation-state" aria-live="polite">${direction}</div>`
      : '';


    return `
      <div class="page-tile
          ${selectable?'selectable':''}
          ${marked&&state.tool==='remove'?'marked':''}
          ${marked&&state.tool==='extract'?'extract-selected':''}
          ${isRotate&&angle!==0?'rotation-edited':''}"
          data-page-tile="${i}"
          ${state.tool==='organize'?'draggable="true"':''}
          ${selectable?`tabindex="0" role="checkbox"
            aria-checked="${marked}"
            aria-label="${state.tool==='extract'?'Extract':'Remove'} page ${p.i+1}"`:''}>

        <div class="thumb-body">
          <img class="page-preview-img rotation-${angle}"
               src="${p.src}"
               alt="PDF page ${p.i+1} — ${direction}"
               draggable="false">
        </div>

        ${source}

        <div class="thumb-footer">
          <strong>Page ${p.i+1}</strong>
          ${actions}
        </div>

        ${status}
      </div>
    `;
  }).join('');

  if(state.tool==='extract'&&!state.files.length){
    $('thumbGrid').innerHTML=
      '<p class="extract-empty">Upload a PDF to preview its pages and select the ones you need.</p>';
  }

  if(state.tool==='crop'){
    $('thumbGrid').querySelectorAll('[data-page-tile]')
      .forEach(tile=>{
        const pageIndex=Number(tile.dataset.pageTile);

        tile.classList.toggle(
          'crop-active',
          pageIndex===state.cropPage
        );

        tile.classList.toggle(
          'crop-configured',
          options().crop_scope==='individual'&&
          !!state.cropRects[pageIndex]
        );

        tile.tabIndex=0;
        tile.setAttribute('role','button');
        tile.setAttribute(
          'aria-label',
          'Crop page '+(Number(tile.dataset.pageTile)+1)
        );
      });

    refreshCropEditor();
  }

  renderPageFooter();
}

function toggleRemove(i){
  const p=state.pages[i];
  if(!p)return;

  if(state.removed.has(p.i)){
    state.removed.delete(p.i);
  }else{
    state.removed.add(p.i);
  }

  const input=$('settingsForm').elements.ranges;

  input.value=selectedRanges(state.removed);
  input.setCustomValidity('');

  $('alertBox').hidden=true;

  renderPages();
  renderFiles();
}

function setupOrganizerEvents(){
  const grid=$('thumbGrid');
  grid.addEventListener('click',e=>{
    const button=e.target.closest('[data-page-action]');
    if(button&&(state.tool==='organize'||state.tool==='rotate')){
      e.preventDefault();
      e.stopPropagation();
      const [action,index]=button.dataset.pageAction.split(':');
      const i=Number(index);
      if(!Number.isInteger(i)||!state.pages[i])return;
      if(action==='rotate'||action==='cw')state.pages[i].rot=(state.pages[i].rot+90)%360;
      else if(action==='ccw')state.pages[i].rot=(state.pages[i].rot+270)%360;
      else if(action==='delete')state.pages.splice(i,1);
      else return;
      renderPages();
      return;
    }
    if(state.tool==='crop'){
      const tile=e.target.closest('[data-page-tile]');

      if(tile){
        state.cropPage=Number(tile.dataset.pageTile);

        if(options().crop_scope==='individual'){
          state.cropRect=state.cropRects[state.cropPage]||null;
        }else{
          state.cropRect=state.cropSharedRect||null;
        }

        renderPages();
        renderFiles();
      }

    }else if(state.tool==='remove'||state.tool==='extract'){
      const tile=e.target.closest('[data-page-tile]');
      if(tile)toggleRemove(+tile.dataset.pageTile);
    }
  });
  grid.addEventListener('keydown',e=>{
    if(state.tool==='crop'&&(e.key==='Enter'||e.key===' ')){
      const tile=e.target.closest('[data-page-tile]');

      if(tile){
        e.preventDefault();
        state.cropPage=Number(tile.dataset.pageTile);

        if(options().crop_scope==='individual'){
          state.cropRect=state.cropRects[state.cropPage]||null;
        }else{
          state.cropRect=state.cropSharedRect||null;
        }

        renderPages();
        renderFiles();
      }
      return;
    }

    if((state.tool==='remove'||state.tool==='extract')&&(e.key===' '||e.key==='Enter')){
      const tile=e.target.closest('[data-page-tile]');
      if(tile){
        e.preventDefault();
        toggleRemove(+tile.dataset.pageTile);
      }
    }
  });
  grid.addEventListener('dragstart',e=>{
    const tile=e.target.closest('[data-page-tile]');
    if(!tile||state.tool!=='organize')return;
    state.dragIndex=+tile.dataset.pageTile;
    tile.classList.add('dragging');
    e.dataTransfer.effectAllowed='move';
    e.dataTransfer.setData('text/plain',String(state.dragIndex));
  });
  grid.addEventListener('dragover',e=>{
    const tile=e.target.closest('[data-page-tile]');
    if(!tile||state.dragIndex===null)return;
    e.preventDefault();
    grid.querySelectorAll('.drag-target').forEach(t=>t.classList.remove('drag-target'));
    tile.classList.add('drag-target');
  });
  grid.addEventListener('drop',e=>{
    const tile=e.target.closest('[data-page-tile]');
    if(!tile||state.dragIndex===null)return;
    e.preventDefault();
    const from=state.dragIndex,to=+tile.dataset.pageTile;
    const moved=state.pages.splice(from,1)[0];
    state.pages.splice(to,0,moved);
    state.dragIndex=null;
    renderPages();
  });
  grid.addEventListener('dragend',()=>{
    state.dragIndex=null;
    grid.querySelectorAll('.dragging,.drag-target').forEach(t=>t.classList.remove('dragging','drag-target'));
  });
}

async function loadAllPages(){
  if(state.files.length){
    resetOrganizer();
    loadPreview();
  }
}


let cropPreviewToken=0;

function cropDrawRect(){
  const box=$('cropSelection');

  if(!box)return;

  const r=state.cropRect;

  box.hidden=!r;

  if(!r)return;

  box.style.left=(r.x0*100)+'%';
  box.style.top=(r.y0*100)+'%';

  box.style.width=((r.x1-r.x0)*100)+'%';
  box.style.height=((r.y1-r.y0)*100)+'%';
}


function ensureCropEditor(){
  if($('cropEditor'))return;

  const grid=$('thumbGrid');
  if(!grid)return;

  const editor=document.createElement('div');

  editor.id='cropEditor';
  editor.className='crop-editor';
  editor.hidden=true;

  editor.innerHTML=`
    <div class="crop-editor-heading">
      <div>
        <strong id="cropPageLabel">Crop preview</strong>
        <p>Draw a rectangle around the area to keep.</p>
      </div>

      <button
        type="button"
        id="cropReset"
        class="outline-small">
        Clear crop
      </button>
    </div>

    <div class="crop-canvas-wrap">
      <div class="crop-canvas" id="cropCanvas">
        <img
          id="cropLargeImage"
          alt="Selected PDF page"
          draggable="false">

        <div
          id="cropSelection"
          class="crop-selection"
          hidden></div>
      </div>
    </div>

    <p class="crop-note">
      Cropping hides content outside the selected area from view,
      but that content may still be recoverable from the PDF.
      Do not use cropping to remove sensitive information.
    </p>
  `;

  grid.parentNode.insertBefore(editor,grid);

  $('cropReset').addEventListener('click',()=>{
    state.cropRect=null;

    if(options().crop_scope==='individual'){
      delete state.cropRects[state.cropPage];
    }else{
      state.cropSharedRect=null;
    }

    cropDrawRect();
    renderPages();
    renderFiles();
  });

  const canvas=$('cropCanvas');

  let start=null;

  function getPoint(event){
    const image=$('cropLargeImage');
    const b=image.getBoundingClientRect();

    if(!b.width||!b.height)return null;

    return {
      x:Math.max(
        0,
        Math.min(1,(event.clientX-b.left)/b.width)
      ),

      y:Math.max(
        0,
        Math.min(1,(event.clientY-b.top)/b.height)
      )
    };
  }

  canvas.addEventListener('pointerdown',event=>{
    if(state.tool!=='crop'||state.cropLoading)return;

    const image=$('cropLargeImage');

    if(!image.complete||!image.naturalWidth)return;

    const p=getPoint(event);
    if(!p)return;

    event.preventDefault();

    start=p;

    canvas.setPointerCapture(event.pointerId);

    state.cropRect={
      x0:p.x,
      y0:p.y,
      x1:p.x,
      y1:p.y
    };

    cropDrawRect();
  });

  canvas.addEventListener('pointermove',event=>{
    if(!start)return;

    const p=getPoint(event);
    if(!p)return;

    state.cropRect={
      x0:Math.min(start.x,p.x),
      y0:Math.min(start.y,p.y),
      x1:Math.max(start.x,p.x),
      y1:Math.max(start.y,p.y)
    };

    cropDrawRect();
  });

  function finish(event){
    if(!start)return;

    const p=getPoint(event);

    if(p){
      state.cropRect={
        x0:Math.min(start.x,p.x),
        y0:Math.min(start.y,p.y),
        x1:Math.max(start.x,p.x),
        y1:Math.max(start.y,p.y)
      };
    }

    start=null;

    if(state.cropRect){
      const r=state.cropRect;

      if(
        r.x1-r.x0<.015 ||
        r.y1-r.y0<.015
      ){
        state.cropRect=null;
      }
    }

    if(options().crop_scope==='individual'){
      if(state.cropRect){
        state.cropRects[state.cropPage]={
          ...state.cropRect
        };
      }else{
        delete state.cropRects[state.cropPage];
      }
    }else{
      state.cropSharedRect=state.cropRect
        ?{...state.cropRect}
        :null;
    }

    cropDrawRect();
    renderPages();
    renderFiles();
  }

  canvas.addEventListener('pointerup',finish);

  canvas.addEventListener('pointercancel',()=>{
    start=null;
    state.cropRect=null;

    cropDrawRect();
    renderFiles();
  });
}


async function refreshCropEditor(){
  if(state.tool!=='crop')return;

  ensureCropEditor();

  const editor=$('cropEditor');

  if(!state.files.length||!state.pages.length){
    editor.hidden=true;
    editor.dataset.page='';

    $('cropPageLabel').textContent='Crop preview';
    $('cropLargeImage').removeAttribute('src');

    cropDrawRect();
    return;
  }

  editor.hidden=false;

  const index=Math.min(
    state.cropPage,
    state.pages.length-1
  );

  const page=state.pages[index];
  const pageKey=String(page.i);

  if(editor.dataset.page===pageKey)return;

  editor.dataset.page=pageKey;

  $('cropPageLabel').textContent=
    'Page '+(page.i+1);

  $('cropLargeImage').src=page.src;

  cropDrawRect();

  const file=state.files[0];
  const token=++cropPreviewToken;

  state.cropLoading=true;
  renderFiles();

  try{
    const form=new FormData();

    form.append('files',file,file.name);
    form.append('start',String(page.i));
    form.append('count','1');
    form.append('max_size','1000');
    form.append('password',options().password||'');

    const res=await fetch('/api/inspect',{
      method:'POST',
      headers:{
        'X-Paperlane-Local':'1'
      },
      body:form
    });

    const result=await res.json();

    if(
      !res.ok ||
      !result.ok ||
      !result.images?.[0]?.src
    ){
      throw new Error(
        result.error||'Could not load crop preview.'
      );
    }

    if(
      token!==cropPreviewToken ||
      state.tool!=='crop' ||
      state.files[0]!==file
    )return;

    $('cropLargeImage').src=result.images[0].src;

  }catch(error){
    if(token===cropPreviewToken&&state.tool==='crop'){
      showError(
        error.message||'Crop preview unavailable.'
      );
    }

  }finally{
    if(token===cropPreviewToken){
      state.cropLoading=false;
      renderFiles();
    }
  }
}


function ensureTextResult(){
  let panel=$('textResult');
  if(panel)return panel;
  panel=document.createElement('section');
  panel.id='textResult';
  panel.className='text-result-panel';
  panel.hidden=true;
  panel.innerHTML=`
    <div class="text-result-heading">
      <strong>Extracted text</strong>
      <div class="text-result-buttons">
        <button id="textCopy" type="button" class="outline-small">Copy all</button>
        <a id="textDownload" class="outline-small" href="#">Download TXT</a>
      </div>
    </div>
    <textarea id="textContent" readonly spellcheck="false" aria-label="Extracted text"></textarea>
    <p id="textResultInfo" class="muted-sm"></p>`;
  $('fileList').insertAdjacentElement('afterend',panel);
  $('textCopy').addEventListener('click',async()=>{
    try{
      await navigator.clipboard.writeText($('textContent').value);
      $('textCopy').textContent='Copied!';
    }catch(error){
      showError('Clipboard permission denied. Select the text and copy manually.');
    }
  });
  return panel;
}

function resetTextResult(){
  const panel=$('textResult');
  if(!panel)return;
  panel.hidden=true;
  $('textContent').value='';
  $('textCopy').textContent='Copy all';
  $('textDownload').removeAttribute('href');
}

function showTextResult(text,url){
  const panel=ensureTextResult();
  panel.hidden=false;
  $('textContent').value=text;
  $('textDownload').href=url;
  $('textResultInfo').textContent=text.trim()
    ? `${text.length.toLocaleString()} characters extracted.`
    : 'No text was detected in this PDF.';
  panel.scrollIntoView({block:'nearest',behavior:'smooth'});
}


let metadataPreviewToken=0;

function ensureMetadataPanel(){
  let panel=$('metadataPanel');
  if(panel)return panel;
  panel=document.createElement('section');
  panel.id='metadataPanel';
  panel.className='metadata-panel';
  panel.hidden=true;
  panel.innerHTML=`
    <h3>Document properties</h3>
    <p class="metadata-help">Information found in this PDF before removal.</p>
    <p id="metadataStatus" class="metadata-status" role="status"></p>
    <div id="metadataFields" class="metadata-fields"></div>
    <p class="metadata-help">Removing these fields does not remove text,
      attachments, annotations, or all potentially identifying information.</p>
  `;
  $('fileList').insertAdjacentElement('afterend',panel);
  return panel;
}

async function inspectMetadata(){
  if(state.tool!=='remove-metadata')return;
  const panel=ensureMetadataPanel();
  const file=state.files[0];
  const token=++metadataPreviewToken;
  if(!file){
    panel.hidden=true;
    return;
  }
  panel.hidden=false;
  $('metadataStatus').textContent='Reading document properties...';
  $('metadataFields').replaceChildren();
  try{
    const data=new FormData();
    data.append('files',file,file.name);
    data.append('password',options().password||'');
    const response=await fetch('/api/metadata',{
      method:'POST',headers:{'X-Paperlane-Local':'1'},body:data
    });
    const result=await response.json();
    if(!response.ok||!result.ok){
      throw new Error(result.error||'Could not read PDF metadata.');
    }
    if(token!==metadataPreviewToken||state.tool!=='remove-metadata'||state.files[0]!==file)return;
    const rows=$('metadataFields');
    const fields=Array.isArray(result.fields)?result.fields:[];
    for(const field of fields){
      const row=document.createElement('div');
      row.className='metadata-row';
      const label=document.createElement('strong');
      label.textContent=String(field.label||'Property');
      const value=document.createElement('span');
      value.textContent=String(field.value||'');
      row.append(label,value);
      rows.append(row);
    }
    const xmp=document.createElement('div');
    xmp.className='metadata-row';
    const xmpLabel=document.createElement('strong');
    xmpLabel.textContent='XMP metadata';
    const xmpValue=document.createElement('span');
    xmpValue.textContent=result.xmp?'Present (will be removed)':'Not present';
    xmp.append(xmpLabel,xmpValue);
    rows.append(xmp);
    $('metadataStatus').textContent=fields.length||result.xmp
      ?'These document properties will be cleared.'
      :'No standard document metadata was found.';
  }catch(error){
    if(token!==metadataPreviewToken||state.tool!=='remove-metadata'||state.files[0]!==file)return;
    $('metadataStatus').textContent=error.message||'Could not inspect metadata.';
  }
}

function main(){
  renderDashboard();
  filterTools();
  setupOrganizerEvents();
  $('toolSearch').addEventListener('focus',()=>{
    if(state.tool)goHome();
  });
  $('toolSearch').addEventListener('input',()=>{
    if(state.tool)goHome();
    filterTools();
  });
  $('clearSearch').addEventListener('click',()=>{
    $('toolSearch').value='';
    filterTools();
    $('toolSearch').focus();
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='/'&&!state.tool&&!['INPUT','TEXTAREA'].includes(document.activeElement?.tagName)){
      e.preventDefault();
      $('toolSearch').focus();
    }
  });
  $('backBtn').addEventListener('click',goHome);
  $('chooseBtn').addEventListener('click',e=>{
    e.stopPropagation();
    $('fileInput').click();
  });
  $('dropZone').addEventListener('click',e=>{
    if(!e.target.closest('button'))$('fileInput').click();
  });
  $('dropZone').addEventListener('keydown',e=>{
    if(e.key==='Enter'||e.key===' '){
      e.preventDefault();
      $('fileInput').click();
    }
  });
  ['dragover','dragenter'].forEach(name=>$('dropZone').addEventListener(name,e=>{
    e.preventDefault();
    $('dropZone').classList.add('drag-over');
  }));
  ['drop','dragleave'].forEach(name=>$('dropZone').addEventListener(name,e=>{
    e.preventDefault();
    $('dropZone').classList.remove('drag-over');
    if(name==='drop'&&e.dataTransfer?.files)addFiles(e.dataTransfer.files);
  }));
  $('fileInput').addEventListener('change',e=>{
    addFiles(e.target.files);
    e.target.value='';
  });
  $('folderInput').addEventListener('change',e=>{
    addFiles(e.target.files);
    e.target.value='';
  });
  $('cameraInput').addEventListener('change',e=>{
    addFiles(e.target.files);
    e.target.value='';
  });
  $('addMore').addEventListener('click',()=>$('fileInput').click());
  $('addFolder').addEventListener('click',()=>$('folderInput').click());
  $('cameraBtn').addEventListener('click',()=>$('cameraInput').click());
  $('clearFiles').addEventListener('click',()=>{
    state.files=[];
    resetTextResult();
    state.removed.clear();
    resetOrganizer();
    renderFiles();
    $('alertBox').hidden=true;
    $('successBox').hidden=true;
  });
  $('restorePages').addEventListener('click',()=>{
    if(state.tool==='remove'||state.tool==='extract'){
      state.removed.clear();

      const input=$('settingsForm').elements.ranges;
      input.value='';
      input.setCustomValidity('');

      renderPages();
      renderFiles();

    }else if(state.files.length){
      resetOrganizer();
      loadPreview();
    }
  });
  $('loadMore').addEventListener('click',()=>loadPreview(true));
  $('loadAll').addEventListener('click',loadAllPages);
  $('runButton').addEventListener('click',run);
  $('cancelOperationButton').addEventListener('click',requestCancellation);
  $('settingsForm').addEventListener('change',e=>{
    if(state.tool==='remove-metadata'&&e.target.name==='password')inspectMetadata();
    if(e.target.name==='rotate_mode'){
      $('pageOrganizer').hidden=state.tool==='rotate'&&e.target.value==='bulk';
    }

    if(e.target.name==='crop_scope'&&state.tool==='crop'){
      state.cropRect=e.target.value==='individual'
        ?(state.cropRects[state.cropPage]||null)
        :(state.cropSharedRect||null);

      cropDrawRect();
      renderPages();
      renderFiles();
    }
  });
  $('settingsForm').addEventListener('input',e=>{
    if(e.target.name==='ranges'&&(state.tool==='remove'||state.tool==='extract'))syncRemoveFromField();
  });
  window.addEventListener('hashchange',()=>{
    if(location.hash.startsWith('#tool-')){
      const tool=location.hash.slice(6);
      if(tools[tool]&&tool!==state.tool)openTool(tool);
    }else if(state.tool)goHome();
  });
  if(location.hash.startsWith('#tool-')&&tools[location.hash.slice(6)]){
    openTool(location.hash.slice(6));
  }
  fetch('/api/health').then(r=>r.json()).then(data=>{
    state.officeAvailable=!!data.office;
    $('engineStatus').textContent=`Local engine ready · ${data.tools} tools`;
    if(state.tool&&officeTools.has(state.tool)){
      $('officeNote').textContent=state.officeAvailable?'LibreOffice available; local Office or browser fallback is also supported.':'Local Microsoft Office or Edge/Chromium can be used as a fallback.';
    }
  }).catch(()=>{
    $('engineStatus').textContent='Local engine unavailable';
  });
}

document.addEventListener('DOMContentLoaded',main);
