# Part B - Regex-Issues

## B1. URL regex

Original regex:
```java
String regex = "https?://.+";
```

Comparison regex:
```text
https?://\S+
```

**Difference:**

- `.+` matches one or more of any character except newline. It includes spaces.
- `\S+` matches one or more non-whitespace characters.

The original regex is too permissive. Given:
```text
Visit my website at http://www.url example.com
```

`https?://.+` will match:
```text
http://www.url example.com
```

including the space and the rest of the line. A URL should not contain unescaped spaces, so this can capture trailing text or unrelated content.

**Corrected Java code:**
```java
String regex = "https?://\\S+";
```

**Why this fixes it:**  
`\S+` stops at whitespace, so the match ends at the first space rather than overmatching into unrelated text.

---

## B2. Zip code regex

Original regex:
```java
Pattern zipPattern = Pattern.compile("^\\d{5}(\\d{4})?$");
```

As a regex, this is:
```text
^\d{5}(\d{4})?$
```

**What it checks incorrectly:**  
It accepts:

- `12345`
- `123451234`

But it does **not** accept the hyphenated form:

- `12345-1234`

The program tells the user to enter `xxxxx` or `xxxxx-xxxx`, but the regex expects five digits optionally followed immediately by four more digits.

**Corrected regex:**
```java
Pattern zipPattern = Pattern.compile("^\\d{5}(-\\d{4})?$");
```

Regex form:
```text
^\d{5}(-\d{4})?$
```

**Why this fixes it:**  
It accepts exactly five digits, optionally followed by a hyphen and exactly four more digits.

---

## B3. HTML phone number patterns

Original patterns:

```html
pattern="[0-9]{4}"
pattern="\d{3}"
pattern="\D{4}"
```

**Problems:**

1. First field:
   ```html
   pattern="[0-9]{4}"
   ```
   This requires **4 digits**, but the field is labeled as a 3-digit area code.

2. Second field:
   ```html
   pattern="\d{3}"
   ```
   This is correct for a 3-digit prefix, assuming JavaScript regex digit behavior.

3. Third field:
   ```html
   pattern="\D{4}"
   ```
   `\D` means **non-digit**, so this requires four non-digit characters. It should require four digits.

Also, the first field’s `size` and placeholder should reflect 3 digits.

**Corrected HTML:**
```html
<!DOCTYPE html>
<html>
<head>
<style>
    input:invalid { border: red solid 3px; }
</style>
</head>

<p>
  <label>
    Enter your phone number in the format 123-456-7890
    <input
      name="tel1"
      type="tel"
      pattern="[0-9]{3}"
      placeholder="###"
      aria-label="3-digit area code"
      size="3"
    />
    -
    <input
      name="tel2"
      type="tel"
      pattern="[0-9]{3}"
      placeholder="###"
      aria-label="3-digit prefix"
      size="3"
    />
    -
    <input
      name="tel3"
      type="tel"
      pattern="[0-9]{4}"
      placeholder="####"
      aria-label="4-digit number"
      size="4"
    />
  </label>
</p>
</html>
```

**Why this fixes it:**  
Each field now validates the correct number of digits: 3 digits, 3 digits, and 4 digits. The HTML `pattern` attribute is matched against the entire input value, so these patterns enforce the intended phone-number component lengths.

---

## B4. Python date regex

Original regex:
```python
pattern = r"^(1[1-9]|1[0-2])/(0[1-9][12][0-9]|3[01])/\w{4}$"
```

**Errors:**

1. Month part:
   ```text
   (1[1-9]|1[0-2])
   ```
   `1[1-9]` matches `11` through `19`, including invalid months `13`–`19`. It also does not match `01`–`09`.

2. Day part:
   ```text
   (0[1-9][12][0-9]|3[01])
   ```
   This is malformed. For example, `0[1-9][12][0-9]` matches four digits such as `0110`, not a two-digit day.

3. Year part:
   ```text
   \w{4}
   ```
   `\w` matches letters, digits, and underscore. A year should be exactly four digits.

**Corrected regex:**
```python
pattern = r"^(0[1-9]|1[0-2])/(0[1-9]|[12][0-9]|3[01])/\d{4}$"
```

**Corrected code:**
```python
import re

def validate_date(date_str):
    pattern = r"^(0[1-9]|1[0-2])/(0[1-9]|[12][0-9]|3[01])/\d{4}$"

    if re.fullmatch(pattern, date_str):
        print("Valid date format.")
    else:
        print("Invalid date format. Please enter the date in the format MM/DD/YYYY.")


date_input = input("Please enter a date in the format MM/DD/YYYY: ")
validate_date(date_input)
```

**Why this fixes it:**  
The regex now accepts months `01`–`12`, days `01`–`31`, and a four-digit year. Note that this still validates only the format, not real calendar correctness such as rejecting `02/31/2024`.

---

## B5. Python filename regex

Original regex:
```python
pattern = r"^[\s]+\.(java,py,cs,txt)$"
```

**Errors:**

1. `[\s]+` matches whitespace, not filename characters. The regex requires one or more whitespace characters before the dot.
2. It does not allow a normal filename before the extension.
3. `(java,py,cs,txt)` uses commas literally. It should use alternation with `|`:
   ```text
   (java|py|cs|txt)
   ```
4. The filename portion should explicitly prevent path separators such as `/` and `\` to reduce path traversal risk.

**Corrected regex:**
```python
pattern = r"^[A-Za-z0-9._-]+\.(java|py|cs|txt)$"
```

**Corrected code:**
```python
import re

def validate_filename(filename):
    pattern = r"^[A-Za-z0-9._-]+\.(java|py|cs|txt)$"

    if re.fullmatch(pattern, filename):
        print("Valid filename format.")
    else:
        print("Invalid filename format. Please enter a filename with an extension.")


filename_input = input(
    "Please enter a filename containing code with one of the following extensions: java, py, cs, txt: "
)
validate_filename(filename_input)
```

**Why this fixes it:**  
The corrected regex requires a non-empty basename made of safe filename characters, followed by a literal dot and one of the allowed extensions. It rejects whitespace-only names and path separators, reducing path traversal and invalid filename risks.


---

## JUST ROUGH DRAFT AND NOTES BELOW THIS POINT


# NOTES
## Rex Eats Regular Expressions for Breakfast
> Some people, when confronted with a problem, think “I know, I’ll use regular expressions.” Now they have two problems.  
-- [Jamie Zawinski](http://www.jwz.org/) in comp.lang.emacs (or [somewhere else](http://regex.info/blog/2006-09-15/247)).


*Rex Eats Regular Expressions for Breakfast* is the tagline and opening header for RexEgg, a detailed online tutorial and reference guide that takes readers from basic regular expression patterns to advanced regex techniques


---

## Summary Sheet for PART B
> MAKE A RESEARCH PLAN, Start a .doc for references

| # | Context | Regex in code | Core error(s) | Corrected regex |
|---|---|---|---|---|
| 1 | Java URL | `https?://.+` | `.+` matches spaces → over-matches past the URL | `https?://\S+` |
| 2 | Java ZIP | `^\d{5}(\d{4})?$` | Optional 4-digit group lacks the `-`; rejects `12345-6789`, accepts `123456789` | `^\d{5}(-\d{4})?$` |
| 3 | HTML phone | `[0-9]{4}` / `\d{3}` / `\D{4}` | Field 1 should be 3 digits; field 3 uses non-digits `\D`; `\d` not portable in HTML patterns | `[0-9]{3}` / `[0-9]{3}` / `[0-9]{4}` |
| 4 | Python date | `^(1[1-9]\|1[0-2])/(0[1-9][12][0-9]\|3[01])/\w{4}$` | Month accepts 13–19, misses 01–09; day branch is 4 chars; `\w` year allows letters/underscore | `^(0[1-9]\|1[0-2])/(0[1-9]\|[12][0-9]\|3[01])/[0-9]{4}$` |
| 5 | Python filename | `^[\s]+\.(java,py,cs,txt)$` | `[\s]+` = whitespace base; literal commas instead of alternation; no real name/ext structure | `^[\w.-]+\.(java\|py\|cs\|txt)$` |

---



---
> Written with [StackEdit](https://stackedit.io/).
