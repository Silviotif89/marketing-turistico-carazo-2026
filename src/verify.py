"""Exercise the conference and activity entry points in Chromium."""
import argparse
import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

cli = argparse.ArgumentParser()
cli.add_argument('url')
cli.add_argument('--captures',type=Path)
args = cli.parse_args()
if args.captures:
    args.captures.mkdir(parents=True,exist_ok=True)

def geometry(page):
    return page.evaluate("""() => {
      const stage = document.querySelector('#frame').getBoundingClientRect();
      const footer = document.querySelector('.footer').getBoundingClientRect();
      const bounds = [...document.querySelectorAll('#slide .ed-head, #slide h1, #slide h2, #slide .ed-lead, #slide .ed-main > *, #slide .ed-credit')];
      return {w:stage.width,h:stage.height, problems:bounds.filter(el=>{
        const r=el.getBoundingClientRect();
        return r.bottom>footer.top+2||r.top<stage.top-2||r.right>stage.right+2||el.scrollWidth>el.clientWidth+2;
      }).map(el=>el.className||el.tagName)};
    }""")

errors, overflow, photos, checked = [], [], {}, []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome',headless=True)
    page = browser.new_page(viewport={'width':1920,'height':1080},accept_downloads=True)
    page.set_default_timeout(5000)
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.goto(args.url,wait_until='domcontentloaded')
    for w,h in [(1920,1080),(1366,768),(1280,720),(1024,768)]:
        page.set_viewport_size({'width':w,'height':h})
        page.keyboard.press('Home')
        for slide in range(1,29):
            title=page.locator('#slide h1,#slide h2').inner_text()
            assert page.locator('#count').inner_text()==f'{slide:02d} / 28'
            report=geometry(page)
            assert abs(report['w']/report['h']-16/9)<.01 and report['w']<=w+2 and report['h']<=h+2
            if report['problems']:
                overflow.append((w,h,slide,title,report['problems']))
            if slide==16:
                profile = page.get_by_label('Tipo de visitante')
                assert profile.locator('option').count()==6
                for option in range(6):
                    profile.select_option(index=option)
                    assert page.locator('#profileFacts h3').inner_text()==profile.locator('option:checked').inner_text()
                    assert page.locator('.globalKicker').inner_text().endswith(f'{option+1:02d} / 06')
                    report=geometry(page)
                    assert not report['problems'], report
                assert 'Nonna Nerina' in page.locator('#result').inner_text()
                page.get_by_role('button', name='Ver caso y aplicación').click()
                assert page.locator('#dialog .caseOfficial').is_visible()
                page.keyboard.press('Escape')
                assert page.locator('#count').inner_text()=='16 / 28'
            if slide==21:
                buttons = page.locator('[data-popcorn]')
                assert buttons.count()==3
                for i,price in enumerate(['5.00','6.50','7.00']):
                    choice = buttons.nth(i)
                    assert price in choice.inner_text()
                    choice.press('Enter')
                    assert choice.get_attribute('aria-pressed')=='true'
                    assert page.locator('#popcorn-result').inner_text().startswith(choice.locator('span').inner_text())
                page.locator('#slide h2').focus()
            if slide==26:
                buttons = page.locator('[data-territory]')
                assert buttons.count()==8
                for button in buttons.all():
                    button.press('Enter')
                    assert button.get_attribute('aria-pressed')=='true'
                    assert page.locator('#territory-panel h3').inner_text()==button.inner_text()
                    assert page.locator('#territory-panel li').count()==3
                    assert not geometry(page)['problems']
                page.locator('#slide h2').focus()
            if args.captures and w==1920:
                page.locator('#slide img').evaluate_all('(images)=>Promise.all(images.map(img=>img.decode().catch(()=>{})))')
                page.screenshot(path=str(args.captures/f'{slide:02d}.png'),animations='disabled')
                photos.update(page.locator('#slide img').evaluate_all('(list)=>Object.fromEntries(list.map(i=>[i.alt, i.naturalWidth]))'))
            if slide==16:
                page.get_by_role('button',name='Reiniciar',exact=True).click()
                assert profile.input_value()=='0'
                page.locator('#slide h2').focus()
            if slide!=28:
                page.keyboard.press('Space' if slide==1 else 'ArrowRight')
    page.get_by_role('button',name='Índice',exact=True).click()
    page.get_by_role('button',name='Explorador de Carazo',exact=True).click()
    assert page.locator('#count').inner_text()=='26 / 28'
    page.reload(wait_until='domcontentloaded')
    page.get_by_role('button',name='Índice',exact=True).click()
    page.get_by_role('button',name='Continuar desde la diapositiva 26',exact=True).click()
    assert page.locator('#count').inner_text()=='26 / 28'
    page.locator('[data-action=full]').click()
    assert page.evaluate('Boolean(document.fullscreenElement)')
    page.locator('[data-action=full]').click()
    page.locator('.footer [data-action=activities]').click()
    buttons = page.locator('#dialog [data-activity]').count()
    assert buttons==22
    for i in range(buttons):
        label = page.locator('#dialog [data-activity]').nth(i).inner_text()
        page.locator('#dialog [data-activity]').nth(i).click()
        assert page.locator('#count').inner_text()==f'Extra {i+1}/22'
        assert page.locator('#slide h2').inner_text()==label
        exercise=page.evaluate('S[idx].data.kind || S[idx].type')
        if args.captures:
            page.screenshot(path=str(args.captures/f'actividad-{i+1:02d}.png'),animations='disabled')
        if exercise=='territory':
            page.locator('#slide [data-muni]').first.click()
            assert page.locator('#dialog a').count()>=2
            page.keyboard.press('Escape')
        if exercise=='profiles':
            for profile in range(6):
                page.locator('#profile').select_option(index=profile)
                page.locator('#slide [data-global-case]').last.click()
                assert page.locator('#dialog .caseOfficial').is_visible()
                photos.update(page.locator('#dialog img').evaluate_all('async images=>Object.fromEntries(await Promise.all(images.map(async i=>{await i.decode().catch(()=>{});return [i.alt,i.naturalWidth]})))'))
                page.keyboard.press('Escape')
        if exercise=='compare':
            page.locator('#slide [data-compare]').first.click()
            assert 'Elegiste' in page.locator('#compareFeedback').inner_text()
        if exercise=='quiz':
            page.locator('#slide [data-answer]').first.click()
            assert page.locator('#qnext').is_enabled()
            page.locator('#qnext').click()
        if exercise=='chat':
            page.locator('#slide [data-chat]').nth(1).click()
            assert 'disponibilidad' in page.locator('#reply').inner_text()
        if exercise=='journey':
            page.locator('#stage').select_option(index=1)
            page.locator('#slide [data-journey="1"]').click()
            assert 'Confianza' in page.locator('#result').inner_text()
        if exercise=='wheel':
            page.locator('#slide [data-action=spin]').click()
            page.get_by_text('Pregunta para el equipo',exact=True).wait_for()
        if exercise=='plan':
            page.get_by_label('Responsable',exact=True).fill('Equipo de práctica')
            page.locator('[data-action=savePlan]').click()
            assert 'Guardado' in page.locator('#planStatus').inner_text()
            with page.expect_download() as download:
                page.locator('[data-action=downloadPlan]').click()
            assert 'Equipo de práctica' in download.value.path().read_text(encoding='utf-8')
        slider=page.locator('#slide input[type=range]').first
        if slider.count():
            slider.focus()
            slider.press('ArrowRight')
            assert page.locator('#result').inner_text().strip()
        checked.append(label)
        page.locator('.footer [data-action=returnCore]').click()
        assert page.locator('#count').inner_text()=='26 / 28'
        page.locator('.footer [data-action=activities]').click()
    page.locator('#dialog [data-action=teams]').click()
    page.locator('#dialog [data-score="0:1"]').click()
    assert page.locator('#dialog .score').first.inner_text()=='1'
    page.keyboard.press('Escape')
    page.locator('.footer [data-action=timer]').click()
    page.locator('#dialog [data-min="1"]').click()
    assert page.locator('#timerDisplay').inner_text()=='01:00'
    if args.url.startswith('file:'):
        page.context.set_offline(True)
        page.reload(wait_until='domcontentloaded')
        assert page.locator('#count').inner_text()=='01 / 28'
        page.keyboard.press('ArrowRight')
        assert page.locator('#count').inner_text()=='02 / 28'
    browser.close()
print(json.dumps({'slides':28,'resolutions':4,'checks':112,'activities':checked,'overflow':overflow,
                  'errors':errors,'photos':photos},ensure_ascii=True))
assert not errors and not overflow
