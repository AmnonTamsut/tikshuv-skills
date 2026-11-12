"""Generate the skill from the canonical Hebrew prompt, or check it is current."""
from pathlib import Path
import argparse
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'tikshuv-web-project'

def generated_files():
    prompt = (ROOT / 'prompts/full-course-guide.txt').read_text(encoding='utf-8')
    markers = list(re.finditer(r'(?m)^([1-7])\. (.+)$', prompt))
    if [m.group(1) for m in markers] != list('1234567'):
        raise ValueError('Expected seven ordered sections in the canonical prompt')
    sections = {}
    for i, match in enumerate(markers):
        stop = markers[i + 1].start() if i + 1 < len(markers) else len(prompt)
        sections[int(match.group(1))] = prompt[match.start():stop].strip()
    state, closing = sections[7].rsplit('\n\n', 1)
    intro = prompt[:markers[0].start()].strip().split('\n\n', 1)[1]
    start = sections[1].replace('מרמת הבסיס בהמשך', 'מרמת הבסיס שבקובץ רמת הקוד')
    teaching = sections[4].replace(
        'במצב מבחן, הכללים בסעיף 6',
        'במצב מבחן, כללי ההערכה שב־references/assessment.md'
    )
    closing = closing.replace('לפי סעיף 7', 'לפי references/learning-state.md')
    closing = closing.replace('שבסעיף 1', 'שבסעיף "איך מתחילים"')
    routes = '## קריאת ההנחיות לפי השלב\n\nבתחילת הליווי קרא את [רמת הקוד](references/code-level.md) ואת [דרישות המחוון](references/rubric-735916-2026.md). אלה מגבלות הבסיס בכל שלב, כולל יצירת שאלות.\n\n- לפני תכנון או מעבר לשלב הבא, קרא את [מסלול הפרויקט](references/project-route.md).\n- לפני בוחן, מבחן או הגנה מדומה, חובה לקרוא את [כללי ההערכה](references/assessment.md). בזמן מבחן כללים אלה גוברים על משוב מיידי ועזרה בפתרון. בקשת רמז אינה מסיימת מבחן.\n- בהמשך מפגש קודם, לפני פתיחת אבחון חדש, קרא את [שמירת המצב](references/learning-state.md) ואת הסיכום או הרשומות שסיפק התלמיד. קרא גם את כללי ההערכה אם נשמר מבחן פעיל. לסיום מפגש השתמש באותו נוהל שמירת מצב.\n\nההפניות יחסיות לתיקיית המיומנות. אם אתה קורא מכתובת אינטרנט, פתח את קובצי ההפניה מאותה תיקייה באותו ריפו וענף. אם אין גישה לקובץ דרוש, בקש את תוכנו; אל תמציא את ההנחיות ואל תציג את המיומנות כאילו נטענה במלואה.\n'
    frontmatter = '---\nname: tikshuv-web-project\ndescription: "ליווי תלמידי י״ד תקשוב בפרויקט HTML, CSS ו־JavaScript לשאלון 735916, מתכנון ובנייה ועד ספר פרויקט ובחנים מותאמים להכנה להגנה."\n---\n'
    main = '\n\n'.join([
        frontmatter.strip(), '# מלווה לפרויקט אינטרנט בי״ד תקשוב', intro,
        routes.strip(), re.sub(r'^1\. ', '## ', start), re.sub(r'^4\. ', '## ', teaching), '## הפעולה הראשונה\n\n' + closing
    ]) + '\n'
    result = {SKILL / 'SKILL.md': main}
    references = {
        'rubric-735916-2026.md': sections[2],
        'code-level.md': sections[3],
        'project-route.md': sections[5].replace('לפי הכללים הבאים', 'לפי [כללי ההערכה](assessment.md)'),
        'assessment.md': sections[6],
        'learning-state.md': state,
    }
    for name, text in references.items():
        text = re.sub(r'^[1-7]\. ', '# ', text, count=1)
        result[SKILL / 'references' / name] = text + '\n'
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check without writing files')
    args = parser.parse_args()
    expected = generated_files()
    stale = []
    for path, content in expected.items():
        if args.check:
            if not path.exists() or path.read_text(encoding='utf-8') != content:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
    if stale:
        print('Out of date: ' + ', '.join(stale), file=sys.stderr)
        return 1
    for path in expected:
        text = path.read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if '://' not in target and not target.startswith('#'):
                linked = (path.parent / target.split('#', 1)[0]).resolve()
                if not linked.is_relative_to(SKILL.resolve()) or not linked.is_file():
                    raise ValueError(f'Broken or external local reference: {path.name}: {target}')
    print(f'{len(expected)} skill files are current; relative references resolve.')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
