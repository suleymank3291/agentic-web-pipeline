import sys
import json
import time
import argparse
from playwright.sync_api import sync_playwright

def run_assertions(page, assertions):
    pass_count = 0
    fail_count = 0
    
    print("\n--- MEASUREMENTS ---")
    
    for ast in assertions:
        ast_type = ast.get("type")
        role = ast.get("role")
        trigger = ast.get("trigger", "scrollY:0")
        expected = ast.get("expected", {})
        
        selector = f"[data-calibration-role='{role}']"
        
        # Trigger
        if trigger.startswith("scrollY:"):
            try:
                y_val = int(trigger.split(":")[1])
                page.evaluate(f"window.scrollTo(0, {y_val})")
                page.wait_for_timeout(300) # let animations settle
            except:
                pass
                
        try:
            if ast_type == "semantic-role":
                tag = page.evaluate(f"document.querySelector(`{selector}`)?.tagName.toLowerCase()")
                if tag != expected.get("tag"):
                    raise Exception(f"Expected tag {expected.get('tag')}, found {tag}")
                print(f"  [PASS] {ast_type} | {role} | tag: {tag}")
                
            elif ast_type == "computed-style":
                prop = expected.get("property")
                val = expected.get("value")
                actual = page.evaluate(f"window.getComputedStyle(document.querySelector(`{selector}`)).getPropertyValue('{prop}')")
                if val not in actual:
                    raise Exception(f"Expected {prop} to contain '{val}', found '{actual}'")
                print(f"  [PASS] {ast_type} | {role} | {prop}: {actual}")
                
            elif ast_type == "geometry-painted-bounds-containment":
                # Check if the element itself and all its descendants are contained within the viewport (or expected containment)
                # also ensure the element itself is not 0x0
                is_contained = page.evaluate(f'''() => {{
                    const el = document.querySelector(`{selector}`);
                    if (!el) return "Element not found";
                    const rect = el.getBoundingClientRect();
                    if (rect.width === 0 || rect.height === 0) return "Trivial PASS: Element is 0x0";
                    
                    const vw = window.innerWidth;
                    const vh = window.innerHeight;
                    
                    if (rect.left < 0 || rect.right > vw || rect.top < 0 || rect.bottom > vh) {{
                        return "Element itself overflows viewport";
                    }}
                    
                    const children = Array.from(el.querySelectorAll('*'));
                    for (const child of children) {{
                        const childRect = child.getBoundingClientRect();
                        if (childRect.width > 0 && childRect.height > 0) {{
                            if (childRect.left < 0 || childRect.right > vw || childRect.top < 0 || childRect.bottom > vh) {{
                                return "Descendant overflows viewport";
                            }}
                        }}
                    }}
                    return "OK";
                }}''')
                if is_contained != "OK":
                    raise Exception(is_contained)
                print(f"  [PASS] {ast_type} | {role} | element and descendants are contained")
                
            elif ast_type == "geometry-viewport-overflow":
                # Only check the element's own rect against viewport width
                overflow_status = page.evaluate(f'''() => {{
                    const el = document.querySelector(`{selector}`);
                    if (!el) return "Element not found";
                    const rect = el.getBoundingClientRect();
                    if (rect.right > window.innerWidth || rect.left < 0) return "Rect overflows viewport width";
                    return "OK";
                }}''')
                if overflow_status != "OK":
                    raise Exception(overflow_status)
                print(f"  [PASS] {ast_type} | {role} | No viewport overflow")
                
            elif ast_type == "page-horizontal-overflow":
                # Global check for page horizontal overflow
                overflow_status = page.evaluate(f'''() => {{
                    if (document.scrollingElement.scrollWidth > window.innerWidth + 2) return "Document scrollWidth overflows viewport width";
                    return "OK";
                }}''')
                if overflow_status != "OK":
                    raise Exception(overflow_status)
                print(f"  [PASS] {ast_type} | PAGE | No horizontal scroll")

            elif ast_type == "geometry-no-overlap":
                other = expected.get("other")
                other_sel = f"[data-calibration-role='{other}']"
                status = page.evaluate(f'''() => {{
                    const a = document.querySelector(`{selector}`);
                    const b = document.querySelector(`{other_sel}`);
                    if (!a || !b) return "missing element";
                    const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
                    const sep = (ra.right <= rb.left || rb.right <= ra.left || ra.bottom <= rb.top || rb.bottom <= ra.top);
                    return sep ? "OK" : "overlap";
                }}''')
                if status != "OK":
                    raise Exception(f"'{role}' overlaps '{other}' ({status})")
                print(f"  [PASS] {ast_type} | {role} vs {other} | no overlap")

            elif ast_type == "geometry-rect":
                tol = expected.get("tol", 30)
                status = page.evaluate("""(args) => {
                    const e = document.querySelector(args.sel);
                    if (!e) return "missing element";
                    const r = e.getBoundingClientRect();
                    const got = {x: r.x, y: r.y, w: r.width, h: r.height};
                    const out = [];
                    for (const k of ['x','y','w','h']) {
                        if (args.exp[k] != null && Math.abs(got[k] - args.exp[k]) > args.tol)
                            out.push(k + ": bekl " + args.exp[k] + " ölç " + Math.round(got[k]));
                    }
                    return out.length ? out.join("; ") : "OK";
                }""", {"sel": selector, "exp": {k: expected.get(k) for k in ("x","y","w","h")}, "tol": tol})
                if status != "OK":
                    raise Exception(f"'{role}' rect off: {status}")
                print(f"  [PASS] {ast_type} | {role} | rect ~OK (±{tol})")

            elif ast_type == "lifecycle-state":
                state = expected.get("state")
                count = page.locator(selector).count()
                if state == "mounted" and count == 0:
                    raise Exception("Element missing")
                if state == "unmounted" and count > 0:
                    raise Exception("Element present but should be unmounted")
                print(f"  [PASS] {ast_type} | {role} | state: {state}")
                
            elif ast_type == "asset-loaded":
                is_loaded = page.evaluate(f'''() => {{
                    const el = document.querySelector(`{selector}`);
                    if (!el) return false;
                    return el.tagName === 'IMG' ? el.naturalWidth > 0 : el.getBoundingClientRect().width > 0;
                }}''')
                if not is_loaded:
                    raise Exception("Asset not loaded or has 0 width")
                print(f"  [PASS] {ast_type} | {role} | asset loaded")
                
            else:
                print(f"  [SKIP] Unknown or unhandled assertion type: {ast_type}")
                pass_count += 1
                continue
                
            pass_count += 1
        except Exception as e:
            print(f"  [FAIL] {ast_type} | {role} | ERROR: {e}")
            fail_count += 1
            
    print("----------------------")
    return fail_count == 0

def run_judge(contract_path, target_url, headless=True):
    with open(contract_path, "r", encoding="utf-8") as f:
        contract = json.load(f)
        
    print(f"\nEvaluating: {target_url}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        viewport = contract.get("viewport", {"width": 1440, "height": 900})
        page = browser.new_page(viewport=viewport)
        page.goto(target_url, wait_until="networkidle")
        page.wait_for_timeout(1000)
        
        passed = run_assertions(page, contract.get("assertions", []))
        browser.close()
        
    return passed

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sabit Test Motoru (Judge Engine)")
    parser.add_argument("contract", help="Path to contract.json")
    parser.add_argument("--url", help="Target URL to test (single run)")
    parser.add_argument("--bootstrap-bad", help="URL of known-bad artifact")
    parser.add_argument("--bootstrap-good", nargs="+", help="URLs of 2+ known-good artifacts")
    
    args = parser.parse_args()
    
    if args.bootstrap_bad and args.bootstrap_good:
        print("=== DOUBLE-BOOTSTRAP MODE ===")
        # Negative Pole
        if run_judge(args.contract, args.bootstrap_bad):
            print("\n❌ FATAL: Negative pole FAILED (Test passed a known-bad artifact). Suite is too loose.")
            sys.exit(1)
        else:
            print("\n✅ Negative pole PASSED (Known-bad artifact properly rejected).")
            
        # Multi-Diversified Positive Pole
        for good_url in args.bootstrap_good:
            if not run_judge(args.contract, good_url):
                print(f"\n❌ FATAL: Positive pole FAILED on {good_url}. Test is overfit to a specific DOM structure.")
                sys.exit(1)
        print("\n✅ Positive pole PASSED (All known-good artifacts accepted).")
        
        print("\n=== JUDGE ENGINE BOOTSTRAP: OK ===")
        sys.exit(0)
        
    elif args.url:
        if run_judge(args.contract, args.url):
            print("\n=== JUDGE RESULT: PASS ===")
            sys.exit(0)
        else:
            print("\n=== JUDGE RESULT: FAIL ===")
            sys.exit(1)
    else:
        print("Provide either --url or BOTH --bootstrap-bad and --bootstrap-good.")
        sys.exit(1)
