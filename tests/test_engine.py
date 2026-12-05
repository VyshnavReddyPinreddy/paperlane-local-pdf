
"""Run from the project root: python -m pytest tests -v"""

import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

import pymupdf as fitz
import pytest
from PIL import Image, ImageDraw

from engine import process, ToolError, ALL_TOOLS


@pytest.fixture
def samples(tmp_path):
    pdf = tmp_path / 'source.pdf'
    d = fitz.open()

    for i in range(4):
        p = d.new_page(width=400, height=500)
        p.insert_text(
            (40, 60),
            f'Unique source page {i+1}',
            fontsize=20
        )

    d.save(pdf)
    d.close()

    pdf2 = tmp_path / 'other.pdf'
    d = fitz.open()
    d.new_page().insert_text(
        (30, 30),
        'Another PDF'
    )
    d.save(pdf2)
    d.close()

    image = tmp_path / 'photo.jpg'
    img = Image.new(
        'RGB',
        (300, 400),
        'white'
    )
    ImageDraw.Draw(img).text(
        (20, 20),
        'Private local image',
        fill='black'
    )
    img.save(image, quality=93)

    return pdf, pdf2, image


def call(tmp_path, tool, files, opts=None):
    output = tmp_path / (
        'job_' + tool.replace('-', '_')
    )
    output.mkdir(exist_ok=True)

    path, name = process(
        tool,
        files,
        [p.name for p in files],
        opts or {},
        output
    )

    assert path.exists()
    assert path.stat().st_size > 0
    return path


def test_all_tools_present():
    assert len(ALL_TOOLS) == 21
    assert 'jpg-pdf' in ALL_TOOLS
    assert 'scan-pdf' not in ALL_TOOLS
    assert 'crop' in ALL_TOOLS


def test_redact_removes_underlying_text(tmp_path):
    src=tmp_path/'confidential.pdf'
    with fitz.open() as doc:
        page=doc.new_page(width=400,height=500)
        page.insert_text((60,100),'SECRET-DATA-123',fontsize=16)
        page.insert_text((60,320),'Keep this paragraph',fontsize=16)
        doc.save(src)
    out=call(tmp_path,'redact',[src],{
        'redactions':[{'page':0,'rect':[.10,.14,.70,.23]}]
    })
    assert out.name.endswith('_redacted.pdf')
    with fitz.open(src) as original:
        assert 'SECRET-DATA-123' in original[0].get_text()
    with fitz.open(out) as cleaned:
        assert cleaned.page_count==1
        text=cleaned[0].get_text()
        assert 'SECRET-DATA-123' not in text
        assert 'Keep this paragraph' in text


def test_redact_different_pages_and_multiple_regions(tmp_path):
    src=tmp_path/'source.pdf'
    with fitz.open() as doc:
        for i in range(3):
            p=doc.new_page(width=400,height=500)
            p.insert_text((50,70),f'private{i}',fontsize=15)
            p.insert_text((50,350),f'public{i}',fontsize=15)
        doc.save(src)
    out=call(tmp_path,'redact',[src],{'redactions':[
        {'page':0,'rect':[.10,.08,.5,.18]},
        {'page':2,'rect':[.10,.08,.5,.18]},
    ]})
    with fitz.open(out) as doc:
        assert 'private0' not in doc[0].get_text()
        assert 'private1' in doc[1].get_text()
        assert 'private2' not in doc[2].get_text()
        assert 'public0' in doc[0].get_text()
        assert 'public2' in doc[2].get_text()


@pytest.mark.parametrize('entries',[
    [],[{'page':0,'rect':[0,0,0,1]}],
    [{'page':10,'rect':[0,0,.5,.5]}],
    [{'page':0,'rect':['0',0,.5,.5]}],
    [{'page':0,'rect':[0,0,float('nan'),1]}]
])
def test_redact_rejects_invalid_regions(tmp_path,samples,entries):
    with pytest.raises(ToolError):
        call(tmp_path,'redact',[samples[0]],{'redactions':entries})


def test_redact_rejects_multi_file(tmp_path,samples):
    with pytest.raises(ToolError,match='exactly one'):
        call(tmp_path,'redact',[samples[0],samples[1]],{
            'redactions':[{'page':0,'rect':[0,0,.5,.5]}]
        })


def test_remove_metadata_document_info_and_xmp(tmp_path):
    src=tmp_path/'private_properties.pdf'
    with fitz.open() as doc:
        page=doc.new_page(width=400,height=500)
        page.insert_text((35,60),'This page content must stay.')
        doc.set_metadata({
            'title':'Confidential title',
            'author':'Author Name',
            'subject':'Private subject',
            'keywords':'internal,test',
            'creator':'Original app',
            'producer':'Original producer',
            'creationDate':'D:20260301000000',
            'modDate':'D:20260302000000',
        })
        doc.set_xml_metadata(
            '<x:xmpmeta xmlns:x="adobe:ns:meta/">'
            '<creator>Hidden user</creator></x:xmpmeta>'
        )
        doc.save(src)

    out=call(tmp_path,'remove-metadata',[src])
    assert out.name.endswith('_metadata_removed.pdf')
    with fitz.open(src) as original:
        assert original.metadata['author']=='Author Name'
        assert original.get_xml_metadata()
    with fitz.open(out) as cleaned:
        assert cleaned.page_count==1
        assert 'This page content must stay.' in cleaned[0].get_text()
        assert cleaned[0].rect.width==pytest.approx(400)
        assert cleaned.get_xml_metadata()==''
        for field in (
            'title','author','subject','keywords','creator',
            'producer','creationDate','modDate','trapped'
        ):
            assert not cleaned.metadata.get(field)


def test_remove_metadata_already_clean(tmp_path, samples):
    out=call(tmp_path,'remove-metadata',[samples[0]])
    with fitz.open(out) as doc:
        assert doc.page_count==4
        assert 'Unique source page 1' in doc[0].get_text()


def test_remove_metadata_rejects_multiple_inputs(tmp_path, samples):
    with pytest.raises(ToolError,match='exactly one'):
        call(tmp_path,'remove-metadata',[samples[0],samples[1]])


def test_metadata_inspection_api(tmp_path):
    from fastapi.testclient import TestClient
    from app import app
    src=tmp_path/'preview_info.pdf'
    with fitz.open() as doc:
        doc.new_page().insert_text((40,50),'Preserved')
        doc.set_metadata({'title':'Proposal','author':'Example Author'})
        doc.set_xml_metadata('<meta>Example private metadata</meta>')
        doc.save(src)
    with TestClient(app,base_url='http://127.0.0.1:8765') as client:
        payload={'files':(src.name,src.read_bytes(),'application/pdf')}
        r=client.post('/api/metadata',
                      headers={'X-Paperlane-Local':'1'},files=payload)
        assert r.status_code==200,r.text
        obj=r.json()
        assert obj['ok'] is True
        assert obj['xmp'] is True
        fields={v['label']:v['value'] for v in obj['fields']}
        assert fields['Title']=='Proposal'
        assert fields['Author']=='Example Author'
        rejected=client.post('/api/metadata',files=payload)
        assert rejected.status_code==403


def test_removed_scan_tool_rejected(tmp_path, samples):
    with pytest.raises(ToolError, match='Unknown tool'):
        call(
            tmp_path,
            'scan-pdf',
            [samples[2]]
        )


def test_merge(tmp_path, samples):
    a, b, _ = samples

    out = call(
        tmp_path,
        'merge',
        [a, b]
    )

    with fitz.open(out) as d:
        assert d.page_count == 5


@pytest.mark.parametrize(
    'mode,extra,expected',
    [
        ('every', {}, 4),
        ('chunks', {'chunk':2}, 2),
        ('ranges', {'ranges':'1-2, 4'}, 2)
    ]
)
def test_split(
    tmp_path, samples, mode, extra, expected
):
    import zipfile

    out = call(
        tmp_path,
        'split',
        [samples[0]],
        {'mode':mode, **extra}
    )

    with zipfile.ZipFile(out) as z:
        assert len(z.namelist()) == expected


def test_remove(tmp_path, samples):
    out = call(
        tmp_path,
        'remove',
        [samples[0]],
        {'ranges':'2-3'}
    )

    with fitz.open(out) as d:
        assert d.page_count == 2
        assert 'page 4' in d[1].get_text()


def test_extract(tmp_path, samples):
    out = call(
        tmp_path,
        'extract',
        [samples[0]],
        {'ranges':'1,4'}
    )

    with fitz.open(out) as d:
        assert d.page_count == 2



def test_crop_single_page(tmp_path, samples):
    out = call(
        tmp_path,
        'crop',
        [samples[0]],
        {
            'crop_scope':'current',
            'crop_page':1,
            'crop_rect':[.1,.2,.8,.9]
        }
    )

    with fitz.open(out) as d:
        assert d.page_count == 4
        assert d[0].rect.width == pytest.approx(400)
        assert d[1].rect.width == pytest.approx(280)
        assert d[1].rect.height == pytest.approx(350)
        assert d[2].rect.width == pytest.approx(400)


def test_crop_selected_pages(tmp_path, samples):
    out = call(
        tmp_path,
        'crop',
        [samples[0]],
        {
            'crop_scope':'ranges',
            'crop_ranges':'1, 3-4',
            'crop_rect':[.25,.1,.75,.9]
        }
    )

    with fitz.open(out) as d:
        assert d[0].rect.width == pytest.approx(200)
        assert d[1].rect.width == pytest.approx(400)
        assert d[2].rect.width == pytest.approx(200)
        assert d[3].rect.width == pytest.approx(200)


def test_crop_all_pages(tmp_path, samples):
    out = call(
        tmp_path,
        'crop',
        [samples[0]],
        {
            'crop_scope':'all',
            'crop_rect':[.1,.1,.9,.9]
        }
    )

    with fitz.open(out) as d:
        assert d.page_count == 4

        for p in d:
            assert p.rect.width == pytest.approx(320)
            assert p.rect.height == pytest.approx(400)


def test_crop_rotated_page(tmp_path):
    source = tmp_path / 'rotated.pdf'

    with fitz.open() as d:
        p = d.new_page(width=400,height=600)
        p.set_rotation(90)
        d.save(source)

    out = call(
        tmp_path,
        'crop',
        [source],
        {
            'crop_scope':'all',
            'crop_rect':[.1,.2,.8,.9]
        }
    )

    with fitz.open(out) as d:
        assert d[0].rotation == 90
        assert d[0].rect.width == pytest.approx(420)
        assert d[0].rect.height == pytest.approx(280)


@pytest.mark.parametrize(
    'rectangle',
    [
        None,
        [],
        [0,0,1],
        [0,0,0,1],
        [-.1,0,.8,1],
        [0,0,1.2,1],
        [0,0,float('nan'),1],
        ['0',0,1,1],
    ]
)
def test_crop_invalid_rectangle(
    tmp_path,
    samples,
    rectangle
):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'crop',
            [samples[0]],
            {'crop_rect':rectangle}
        )



def test_crop_individual_pages(tmp_path, samples):
    out = call(
        tmp_path,
        'crop',
        [samples[0]],
        {
            'crop_scope':'individual',
            'crop_pages':[
                {
                    'page':0,
                    'rect':[0,0,.5,.5]
                },
                {
                    'page':2,
                    'rect':[.25,.25,.75,.75]
                }
            ]
        }
    )

    with fitz.open(out) as d:
        assert d.page_count == 4

        assert d[0].rect.width == pytest.approx(200)
        assert d[0].rect.height == pytest.approx(250)

        assert d[1].rect.width == pytest.approx(400)
        assert d[1].rect.height == pytest.approx(500)

        assert d[2].rect.width == pytest.approx(200)
        assert d[2].rect.height == pytest.approx(250)

        assert d[3].rect.width == pytest.approx(400)


def test_crop_individual_empty(tmp_path, samples):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'crop',
            [samples[0]],
            {
                'crop_scope':'individual',
                'crop_pages':[]
            }
        )


def test_crop_individual_duplicate_page(tmp_path, samples):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'crop',
            [samples[0]],
            {
                'crop_scope':'individual',
                'crop_pages':[
                    {'page':0,'rect':[0,0,.5,.5]},
                    {'page':0,'rect':[0,0,.8,.8]}
                ]
            }
        )


def test_crop_invalid_scope(tmp_path, samples):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'crop',
            [samples[0]],
            {
                'crop_scope':'invalid',
                'crop_rect':[.1,.1,.9,.9]
            }
        )


def test_crop_invalid_page(tmp_path, samples):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'crop',
            [samples[0]],
            {
                'crop_scope':'current',
                'crop_page':99,
                'crop_rect':[.1,.1,.9,.9]
            }
        )



def test_pdf_text_direct(tmp_path, samples):
    output=call(tmp_path,'pdf-text',[samples[0]],{'text_mode':'direct'})
    value=output.read_text(encoding='utf-8')
    assert output.suffix == '.txt'
    assert 'Unique source page 1' in value
    assert 'Unique source page 4' in value
    assert '--- Page 2 ---' in value


def test_pdf_text_auto_extracts_existing_text(tmp_path, samples):
    output = call(tmp_path, 'pdf-text', [samples[0]], {'text_mode': 'auto'})
    assert 'Unique source page 3' in output.read_text(encoding='utf-8')


def test_pdf_text_invalid_mode(tmp_path, samples):
    with pytest.raises(ToolError,match='Invalid text extraction'):
        call(tmp_path,'pdf-text',[samples[0]],{'text_mode':'wrong'})


def test_pdf_text_requires_one_input(tmp_path,samples):
    with pytest.raises(ToolError,match='exactly one'):
        call(tmp_path,'pdf-text',[samples[0],samples[1]],{'text_mode':'direct'})

def test_organize(tmp_path, samples):
    out = call(
        tmp_path,
        'organize',
        [samples[0]],
        {
            'pages': [
                {'file':0, 'i':3, 'rot':90},
                {'file':0, 'i':0, 'rot':0}
            ]
        }
    )

    with fitz.open(out) as d:
        assert d.page_count == 2
        assert d[0].rotation == 90
        assert 'page 4' in d[0].get_text()


def test_images_to_pdf(tmp_path, samples):
    image = samples[2]

    out = call(
        tmp_path,
        'jpg-pdf',
        [image, image],
        {'size':'a4'}
    )

    with fitz.open(out) as d:
        assert d.page_count == 2


def test_image_conversion_respects_order(tmp_path):
    """
    If images are supplied in blue, red order,
    the resulting PDF must have blue page first.
    """
    red = tmp_path / 'red.png'
    blue = tmp_path / 'blue.png'

    Image.new(
        'RGB', (200, 200), (255, 0, 0)
    ).save(red)

    Image.new(
        'RGB', (200, 200), (0, 0, 255)
    ).save(blue)

    out = call(
        tmp_path,
        'jpg-pdf',
        [blue, red],
        {'size':'original'}
    )

    with fitz.open(out) as doc:
        assert doc.page_count == 2

        first = doc[0].get_pixmap(
            colorspace=fitz.csRGB,
            alpha=False
        )
        second = doc[1].get_pixmap(
            colorspace=fitz.csRGB,
            alpha=False
        )

        def center_rgb(pix):
            x = pix.width // 2
            y = pix.height // 2
            return pix.pixel(x, y)[:3]

        r1, g1, b1 = center_rgb(first)
        r2, g2, b2 = center_rgb(second)

        assert b1 > 200 and r1 < 60 and g1 < 60
        assert r2 > 200 and g2 < 60 and b2 < 60


def test_pdf_to_jpg(tmp_path, samples):
    import zipfile

    out = call(
        tmp_path,
        'pdf-jpg',
        [samples[0]],
        {'dpi':96}
    )

    with zipfile.ZipFile(out) as z:
        assert len(z.namelist()) == 4
        assert all(
            z.read(s).startswith(b'\xff\xd8')
            for s in z.namelist()
        )


def test_compression(tmp_path, samples):
    for level in (
        'lossless',
        'balanced',
        'strong'
    ):
        out = call(
            tmp_path,
            'compress',
            [samples[0]],
            {'level':level}
        )

        with fitz.open(out) as d:
            assert d.page_count == 4
            assert 'source' in d[0].get_text()


def test_rotate(tmp_path, samples):
    out = call(
        tmp_path,
        'rotate',
        [samples[0]],
        {'scope':'odd', 'angle':90}
    )

    with fitz.open(out) as d:
        assert [
            p.rotation for p in d
        ] == [90, 0, 90, 0]


def test_page_numbers(tmp_path, samples):
    out = call(
        tmp_path,
        'page-numbers',
        [samples[0]],
        {
            'style':'full',
            'start':2
        }
    )

    with fitz.open(out) as d:
        assert 'Page 2 of 5' in d[0].get_text()


def test_watermark(tmp_path, samples):
    out = call(
        tmp_path,
        'watermark',
        [samples[0]],
        {
            'text':'SECRET',
            'angle':0
        }
    )

    with fitz.open(out) as d:
        assert 'SECRET' in d[0].get_text()


def test_protect_unlock(tmp_path, samples):
    locked = call(
        tmp_path,
        'protect',
        [samples[0]],
        {
            'user_password':'hello123',
            'owner_password':'owner456'
        }
    )

    d = fitz.open(locked)
    assert d.needs_pass
    assert not d.authenticate('wrong')
    assert d.authenticate('hello123')
    d.close()

    unlocked = call(
        tmp_path,
        'unlock',
        [locked],
        {'password':'hello123'}
    )

    with fitz.open(unlocked) as d:
        assert not d.needs_pass
        assert d.page_count == 4


def test_invalid_ranges(tmp_path, samples):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'remove',
            [samples[0]],
            {'ranges':'999'}
        )


def test_batch(tmp_path, samples):
    import zipfile

    a, b, _ = samples

    out = call(
        tmp_path,
        'rotate',
        [a, b],
        {'angle':180}
    )

    with zipfile.ZipFile(out) as z:
        assert len(z.namelist()) == 2


def test_cancel_operation_api(tmp_path, samples):
    from fastapi.testclient import TestClient
    from app import app

    job_id = 'b' * 32
    with TestClient(app,base_url='http://127.0.0.1:8765') as client:
        bad = client.post(
            '/api/cancel/invalid',
            headers={'X-Paperlane-Local':'1'}
        )
        assert bad.status_code == 404

        cancel = client.post(
            '/api/cancel/' + job_id,
            headers={'X-Paperlane-Local':'1'}
        )
        assert cancel.status_code == 200
        assert cancel.json()['ok'] is True

        source = samples[0]
        response = client.post(
            '/api/run/pdf-text',
            headers={
                'X-Paperlane-Local':'1',
                'X-Paperlane-Job':job_id
            },
            files={'files':(
                source.name,source.read_bytes(),'application/pdf'
            )},
            data={'options':'{"text_mode":"direct"}'}
        )
        assert response.status_code == 400
        assert response.json()['error'] == 'Operation cancelled.'


def test_local_http_api(tmp_path, samples):
    from fastapi.testclient import TestClient
    from app import app

    with TestClient(
        app,
        base_url='http://127.0.0.1:8765'
    ) as client:
        health = client.get('/api/health')
        assert health.status_code == 200
        assert health.json()['tools'] == 21

        forbidden = client.post('/api/run/merge')
        assert forbidden.status_code == 403

        pdf = samples[0]
        payload = {
            'files': (
                pdf.name,
                pdf.read_bytes(),
                'application/pdf'
            )
        }

        r = client.post(
            '/api/inspect',
            headers={
                'X-Paperlane-Local':'1'
            },
            files=payload
        )

        assert r.status_code == 200, r.text
        assert r.json()['total'] == 4

        r = client.post(
            '/api/run/rotate',
            headers={
                'X-Paperlane-Local':'1'
            },
            files=payload,
            data={
                'options':'{"angle":90}'
            }
        )

        assert r.status_code == 200, r.text

        job = r.json()
        download = client.get(
            job['download_url']
        )

        assert download.status_code == 200
        assert download.content.startswith(b'%PDF')


def test_removed_scan_api(tmp_path, samples):
    from fastapi.testclient import TestClient
    from app import app

    image = samples[2]

    with TestClient(
        app,
        base_url='http://127.0.0.1:8765'
    ) as client:
        response = client.post(
            '/api/run/scan-pdf',
            headers={
                'X-Paperlane-Local':'1'
            },
            files={
                'files':(
                    image.name,
                    image.read_bytes(),
                    'image/jpeg'
                )
            }
        )

        assert response.status_code == 404


def test_office_html(tmp_path):
    from engine import find_libreoffice

    if not find_libreoffice():
        pytest.skip('LibreOffice not installed')

    src = tmp_path / 'sample.html'
    src.write_text(
        '<html><body><h1>Local HTML</h1>'
        '<p>A private report.</p></body></html>'
    )

    out = call(
        tmp_path,
        'html-pdf',
        [src]
    )

    with fitz.open(out) as d:
        assert d.page_count >= 1


def test_office_formats(tmp_path):
    from engine import find_libreoffice

    if not find_libreoffice():
        pytest.skip('LibreOffice not installed')

    import docx
    import pptx
    import openpyxl

    word = tmp_path / 'sample.docx'
    d = docx.Document()
    d.add_paragraph(
        'Offline private Word content'
    )
    d.save(word)

    presentation = tmp_path / 'sample.pptx'
    p = pptx.Presentation()
    slide = p.slides.add_slide(
        p.slide_layouts[5]
    )
    slide.shapes.title.text = 'Offline PPT'
    p.save(presentation)

    spreadsheet = tmp_path / 'sample.xlsx'
    w = openpyxl.Workbook()
    w.active['A1'] = 'Local Excel'
    w.save(spreadsheet)

    for tool, path in [
        ('word-pdf', word),
        ('powerpoint-pdf', presentation),
        ('excel-pdf', spreadsheet)
    ]:
        out = call(
            tmp_path,
            tool,
            [path]
        )

        with fitz.open(out) as result:
            assert result.page_count >= 1


def test_organize_multiple_sources_reorder_rotate_delete(
    tmp_path, samples
):
    a, b, _ = samples

    opts = {
        'pages': [
            {'file':1, 'i':0, 'rot':90},
            {'file':0, 'i':3, 'rot':0},
            {'file':0, 'i':0, 'rot':180}
        ]
    }

    out = call(
        tmp_path,
        'organize',
        [a, b],
        opts
    )

    with fitz.open(out) as d:
        assert d.page_count == 3
        assert 'Another PDF' in d[0].get_text()
        assert d[0].rotation == 90
        assert 'page 4' in d[1].get_text()
        assert d[2].rotation == 180


def test_extract_blank_is_rejected(tmp_path, samples):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'extract',
            [samples[0]],
            {'ranges':''}
        )


def test_invalid_organize_sources(tmp_path, samples):
    a, b, _ = samples

    with pytest.raises(ToolError):
        call(
            tmp_path,
            'organize',
            [a, b],
            {
                'pages': [
                    {'file':2, 'i':0, 'rot':0}
                ]
            }
        )

    with pytest.raises(ToolError):
        call(
            tmp_path,
            'organize',
            [a, b],
            {
                'pages': [
                    {'file':0, 'i':0, 'rot':0},
                    {'file':0, 'i':0, 'rot':0}
                ]
            }
        )


def test_one_pdf_only_api(tmp_path, samples):
    from fastapi.testclient import TestClient
    from app import app

    a, b, _ = samples

    with TestClient(
        app,
        base_url='http://127.0.0.1:8765'
    ) as client:
        files = [
            (
                'files',
                (
                    x.name,
                    x.read_bytes(),
                    'application/pdf'
                )
            )
            for x in (a, b)
        ]

        for tool in (
            'split',
            'remove',
            'extract'
        ):
            r = client.post(
                '/api/run/' + tool,
                headers={
                    'X-Paperlane-Local':'1'
                },
                files=files,
                data={
                    'options':'{"ranges":"1"}'
                }
            )

            assert r.status_code == 400
            assert 'exactly one' in r.json()['error']


def test_conversion_prefers_libreoffice(
    tmp_path, monkeypatch
):
    import conversion

    src = tmp_path / 'document.docx'
    src.write_bytes(b'test')
    output = tmp_path / 'document.pdf'

    called = []

    monkeypatch.setattr(
        conversion,
        'find_libreoffice',
        lambda:'/fake/soffice'
    )

    def fake_lo(src, dest, temp, executable):
        called.append('libreoffice')
        dest.write_bytes(b'%PDF-1.7')

    monkeypatch.setattr(
        conversion,
        '_libreoffice_pdf',
        fake_lo
    )

    monkeypatch.setattr(
        conversion,
        '_microsoft_pdf',
        lambda *args:called.append('office')
    )

    assert conversion.convert_to_pdf(
        src,
        output,
        tmp_path,
        'word-pdf'
    ) == 'LibreOffice'

    assert called == ['libreoffice']


@pytest.mark.parametrize(
    'tool',
    [
        'word-pdf',
        'powerpoint-pdf',
        'excel-pdf'
    ]
)
def test_conversion_microsoft_fallback(
    tmp_path, monkeypatch, tool
):
    import conversion

    src = tmp_path / {
        'word-pdf':'file.docx',
        'powerpoint-pdf':'file.pptx',
        'excel-pdf':'file.xlsx'
    }[tool]

    src.write_bytes(b'test')
    output = tmp_path / 'output.pdf'
    called = []

    monkeypatch.setattr(
        conversion,
        'find_libreoffice',
        lambda:None
    )

    def fake_microsoft(source, dest, kind):
        called.append(kind)
        dest.write_bytes(b'%PDF-1.7')

    monkeypatch.setattr(
        conversion,
        '_microsoft_pdf',
        fake_microsoft
    )

    assert conversion.convert_to_pdf(
        src,
        output,
        tmp_path,
        tool
    ) == 'Microsoft Office'

    assert called == [tool]


def test_conversion_falls_back_after_libreoffice_failure(
    tmp_path, monkeypatch
):
    import conversion

    src = tmp_path / 'file.docx'
    src.write_bytes(b'test')
    output = tmp_path / 'output.pdf'

    monkeypatch.setattr(
        conversion,
        'find_libreoffice',
        lambda:'/fake/soffice'
    )

    def failing_lo(source, dest, temp, command):
        dest.write_bytes(b'partial')
        raise conversion.ConversionError(
            'LibreOffice failed'
        )

    monkeypatch.setattr(
        conversion,
        '_libreoffice_pdf',
        failing_lo
    )

    def fake_ms(source, dest, kind):
        assert not dest.exists()
        dest.write_bytes(b'%PDF-1.7')

    monkeypatch.setattr(
        conversion,
        '_microsoft_pdf',
        fake_ms
    )

    assert conversion.convert_to_pdf(
        src,
        output,
        tmp_path,
        'word-pdf'
    ) == 'Microsoft Office'


def test_conversion_html_chromium_fallback(
    tmp_path, monkeypatch
):
    import conversion

    src = tmp_path / 'file.html'
    src.write_text('<h1>Local</h1>')
    output = tmp_path / 'file.pdf'

    monkeypatch.setattr(
        conversion,
        'find_libreoffice',
        lambda:None
    )

    def fake_chromium(source, dest):
        dest.write_bytes(b'%PDF-1.7')

    monkeypatch.setattr(
        conversion,
        '_chromium_html_pdf',
        fake_chromium
    )

    assert conversion.convert_to_pdf(
        src,
        output,
        tmp_path,
        'html-pdf'
    ) == 'Chromium'


def test_conversion_both_engines_fail(
    tmp_path, monkeypatch
):
    import conversion

    src = tmp_path / 'file.docx'
    src.write_bytes(b'test')

    monkeypatch.setattr(
        conversion,
        'find_libreoffice',
        lambda:None
    )

    def failing_ms(*args):
        raise conversion.ConversionError(
            'Office not available'
        )

    monkeypatch.setattr(
        conversion,
        '_microsoft_pdf',
        failing_ms
    )

    with pytest.raises(
        conversion.ConversionError,
        match='Office not available'
    ):
        conversion.convert_to_pdf(
            src,
            tmp_path / 'out.pdf',
            tmp_path,
            'word-pdf'
        )


def test_rotate_individual_directions(
    tmp_path, samples
):
    out = call(
        tmp_path,
        'rotate',
        [samples[0]],
        {
            'page_rotations':[
                90, 270, 0, 180
            ]
        }
    )

    with fitz.open(out) as doc:
        assert [
            p.rotation for p in doc
        ] == [90, 270, 0, 180]


def test_rotate_rejects_invalid_per_page(
    tmp_path, samples
):
    with pytest.raises(ToolError):
        call(
            tmp_path,
            'rotate',
            [samples[0]],
            {
                'page_rotations':[
                    90, 0
                ]
            }
        )

    with pytest.raises(ToolError):
        call(
            tmp_path,
            'rotate',
            [samples[0]],
            {
                'page_rotations':[
                    90, 0, 0, 45
                ]
            }
        )


def test_progress_callback(tmp_path, samples):
    events = []

    destination = tmp_path / 'progress_job'
    destination.mkdir()

    result, _ = process(
        'rotate',
        [samples[0]],
        ['source.pdf'],
        {
            'page_rotations':[
                90, 0, 270, 0
            ]
        },
        destination,
        lambda p,m:events.append((p,m))
    )

    assert result.is_file()
    assert events
    assert events[-1][0] == 99

    assert all(
        0 <= p <= 99
        for p, _ in events
    )
