# 🧺 `object/automate_creators/bulk` — Many Classes at Once

`create_simple_object_bulk` makes many classes (or instances) from one source: a list of `BulkCase`
objects, a list of dictionaries, the rows of a table, or a text in JSON, YAML or CSV. The **form of the
source decides** how it is read, so one function takes them all. Use it for a family of similar
constants, for a table you keep in a file, or for definitions that come from outside the program.

```python
from simplibs.object import create_simple_object_bulk

classes = create_simple_object_bulk("class_name,default\nWidth,2\nHeight,3")
[cls.__name__ for cls in classes]      # -> ['Width', 'Height']
[cls().value for cls in classes]       # -> [2, 3]
```

## Which for what

| Your source | The runner | Can it make a composite? |
|-------------|-----------|--------------------------|
| `BulkCase(...)` objects | `create_simple_object_bulk_from_bulk_case_class` | yes |
| dictionaries with the arguments of `BulkCase` | `create_simple_object_bulk_from_dicts` | yes |
| rows of a table (lists or tuples) | `create_simple_object_bulk_from_table` | no |
| a JSON text | `create_simple_object_bulk_from_json` | no |
| a YAML text (needs `PyYAML`) | `create_simple_object_bulk_from_yaml` | no |
| a CSV text | `create_simple_object_bulk_from_csv` | no |

## A note on how the source is recognised

The router looks at the source and takes the first rule that fits:

| The source is | It is read as |
|---------------|---------------|
| a list or tuple whose first item is a `BulkCase` | `BulkCase` objects |
| a list or tuple whose first item is a `dict` | dictionaries |
| a list or tuple whose first item is a list or tuple | the rows of a table |
| an empty list or tuple | nothing: the result is `[]` |
| a text that starts with `[` | JSON |
| a text whose first line is `class_name` alone, or has `class_name` and a `,` or `;` | CSV |
| any other text | YAML |

The **first item** decides, and the runner then checks every item, so a list that mixes kinds is refused
at the item that does not fit.

## A note on what a text can hold

JSON, YAML and CSV carry data, and a class of a composite needs classes (`inners`) and functions (`logic`),
which a text cannot hold. A text therefore makes **constants**; for a composite use dictionaries or
`BulkCase`. Two consequences: in JSON and YAML leave `value_type` out, because there is no way to write a
type and it is inferred from `default`; in CSV `value_type` is a name (`int`, `str`, `float`, `bool`) and
the columns `validate`, `logic` and `decompose` must stay empty.

## A note on one bad item

A source with one bad item returns **nothing**: the error is raised and no list is given, and it names the
position of the item (`index 1`). Dictionaries and table rows are all turned into `BulkCase` objects before
the first class is made; in a list of `BulkCase` objects a later item of another type is found while the
earlier ones are being made, and those classes are discarded.

---

## 🧭 Table of Contents

* [`create_simple_object_bulk`](#create_simple_object_bulk)
* [`BulkCase`](#bulkcase)
* [The runners behind it](#the-runners-behind-it)
* [The columns of a CSV](#the-columns-of-a-csv)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-bulk--many-classes-at-once)

---

### `create_simple_object_bulk`

Makes the classes or instances that the source describes, in the order of the source.

**Parameters:**
* `source` (*list | tuple | str*): `BulkCase` objects, dictionaries or table rows in a list or tuple; or a text in JSON, YAML or CSV.

**Returns:**
* `list`: The classes, or the instances for a case with `return_instance=True`, in the order of the source.

**Raises:**
* `SimpleRuntimeError` (`OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR`, also a `TypeError`): the source is neither a sequence nor a text.
* `SimpleRuntimeError` (`OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR`, also a `TypeError`): the first item is none of the three kinds.
* Everything that the chosen runner raises ([the errors](#errors-of-this-package)), and the errors of the creators for a case that is not valid.

**Example usage:**
```python
from simplibs.object import BulkCase, create_simple_object, create_simple_object_bulk

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)

cases = [
    BulkCase("Count", default=4),
    BulkCase("Area", inners=(Width, Height), logic=lambda width, height: width * height),
]
[cls().value for cls in create_simple_object_bulk(cases)]                                    # -> [4, 6]
[cls.__name__ for cls in create_simple_object_bulk([{"class_name": "Depth", "default": 5}])]  # -> ['Depth']
[cls().value for cls in create_simple_object_bulk([["Size", 7], ["Label", "x"]])]            # -> [7, 'x']
[cls.__name__ for cls in create_simple_object_bulk('[{"class_name": "Level", "default": 1}]')]   # -> ['Level']
[cls().value for cls in create_simple_object_bulk("- class_name: Title\n  default: abc\n")]    # -> ['abc']
create_simple_object_bulk([])                                                                # -> []
create_simple_object_bulk(5)                                                                 # -> raises: a number is not a source
create_simple_object_bulk([5])                                                               # -> raises: the first item is none of the three kinds
```

**Under the hood:**
```python
    # 1. A sequence: the first item decides
    if isinstance(source, (list, tuple)):
        # 1.1 An empty sequence creates nothing
        if not source:
            return create_simple_object_bulk_from_dicts([])
        first_item = source[0]
        # 1.2 BulkCase instances
        if isinstance(first_item, BulkCase):
            return create_simple_object_bulk_from_bulk_case_class(tuple(source))
        # 1.3 Dictionaries
        if isinstance(first_item, dict):
            return create_simple_object_bulk_from_dicts(source)
        # 1.4 Rows of a table
        if isinstance(first_item, (list, tuple)):
            return create_simple_object_bulk_from_table(source)
    # 2. A string: the start of the text decides
    if isinstance(source, str):
        cleaned = source.strip()
        # 2.1 JSON starts with a bracket
        if cleaned.startswith("["):
            return create_simple_object_bulk_from_json(cleaned)
        # 2.2 CSV has `class_name` and a separator in its first line, or only `class_name` (a table of one column)
        first_line = cleaned.splitlines()[0] if cleaned else ""
        if first_line.strip().strip('"') == "class_name" or (
            "class_name" in first_line and ("," in first_line or ";" in first_line)
        ):
            return create_simple_object_bulk_from_csv(cleaned)
        # 2.3 The rest is read as YAML
        return create_simple_object_bulk_from_yaml(cleaned)
```

[▲ Back to top](#-table-of-contents)

---

### `BulkCase`

One definition of a bulk: the arguments of [`create_simple_object`](README_OBJECT_AUTOMATE_CREATORS.md#create_simple_object)
kept as data. It is a dataclass, and it checks the shape of the definition when it is made, so a case that
cannot work is refused at once and not when the bulk runs.

**Parameters:** the same as `create_simple_object`, with the same defaults.
* `class_name` (*str*): The name of the class.
* `default` (*Any*, default `UNSET`): The value of a constant.
* `inners` (*tuple of classes*, default `UNSET`): The inners of a composite.
* `value_type` (*type*, default `UNSET`), `validate`, `logic`, `decompose` (*Callable*, default `UNSET`): As in the creator.
* `return_instance` (*bool*, default `False`), `mixins` (*tuple*, default `()`), `as_atom` (*bool*, default `False`), `mutable` (*bool*, default `True`): What kind of result.

**Returns:**
* `BulkCase`: A case; `case.create_simple_object()` makes its class or instance.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_CREATOR_DEFAULT_MISSING_ERROR`): a constant without `default`.
* `SimpleDefinitionError` (`OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR`, `OBJECT_CREATOR_CONSTANT_HAS_NOT_DECOMPOSE_ERROR`): a constant with `logic` or `decompose`.
* `SimpleDefinitionError` (`OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR`, `OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR`, `OBJECT_CREATOR_COMPOSITE_HAS_NOT_DEFAULT_ERROR`): a composite without `inners` or `logic`, or with `default`.

**Example usage:**
```python
case = BulkCase("Count", default=4)
case.create_simple_object().meta.default       # -> 4
BulkCase("Fixed", default=4, return_instance=True, mutable=False).create_simple_object().value   # -> 4
BulkCase("Count")                              # -> raises: a constant needs a default
BulkCase("Area", inners=(Width, Height))       # -> raises: a composite needs logic
```

**Under the hood:**
```python
        # 2. Leaf constant definition checks
        if self.inners is UNSET:
            validate_constant_has_default(self.class_name, self.default)
            validate_constant_has_not_logic(self.class_name, self.logic)
            validate_constant_has_not_decompose(self.class_name, self.decompose)

        # 3. Composite object definition checks
        else:
            validate_composite_has_inners(self.class_name, self.inners)
            validate_composite_has_logic(self.class_name, self.logic)
            validate_composite_has_not_default(self.class_name, self.default)
```

[▲ Back to top](#-table-of-contents)

---

### The runners behind it

The router calls these; you can call one directly when you already know the form of the source. They are
imported from `simplibs.object.automate_creators.bulk.specific_bulks`.

| Runner | Takes | Notes |
|--------|-------|-------|
| `create_simple_object_bulk_from_bulk_case_class(bulk_dicts)` | an iterable of `BulkCase` | The base of all the others. An item that is not a `BulkCase` is refused. |
| `create_simple_object_bulk_from_dicts(dicts)` | a list or tuple of dictionaries | The keys are the arguments of `BulkCase`; an unknown key or a missing `class_name` is refused with its position. |
| `create_simple_object_bulk_from_table(table)` | a list or tuple of rows | Columns in this order: `class_name`, `default`, `value_type`, `validate`, `logic`, `decompose`, `return_instance`. A short row leaves the rest at their defaults. |
| `create_simple_object_bulk_from_json(json_string)` | a JSON text | The root has to be an array of objects. |
| `create_simple_object_bulk_from_yaml(yaml_string)` | a YAML text | A list of mappings. It is read with `safe_load`, so a tag that would run Python is refused. `PyYAML` is imported only here. |
| `create_simple_object_bulk_from_csv(csv_string)` | a CSV text with a header | [The columns](#the-columns-of-a-csv). |

**Example usage:**
```python
from simplibs.object.automate_creators.bulk.specific_bulks import (
    create_simple_object_bulk_from_dicts,
    create_simple_object_bulk_from_table,
)

[cls().value for cls in create_simple_object_bulk_from_table([["Size", 7, int], ["Label", "x", str]])]   # -> [7, 'x']
[cls().value for cls in create_simple_object_bulk_from_dicts([{"class_name": "Depth", "default": 5}])]   # -> [5]
create_simple_object_bulk_from_dicts([{"class_name": "Depth", "defualt": 5}])   # -> raises: the key 'defualt' is not an argument of BulkCase
create_simple_object_bulk_from_dicts([{"class_name": "Depth", "default": 5}, 7])   # -> raises: the item at index 1 is not a dictionary
create_simple_object_bulk_from_dicts({"class_name": "Depth", "default": 5})   # -> raises: a dictionary is not a list of dictionaries
```

**Under the hood:**
```python
    # 2. One BulkCase per dictionary
    allowed = {field.name for field in fields(BulkCase)}
    bulk = []
    for index, item in enumerate(dicts):
        # 2.1 A dictionary
        if not isinstance(item, dict):
            raise_bulk_item_is_not_dict(item, index)

        # 2.2 Only keys that a case has, and the name it needs
        unknown = tuple(sorted(str(key) for key in item if key not in allowed))
        missing = () if "class_name" in item else ("class_name",)
        if unknown or missing:
            raise_bulk_dict_not_valid(index, unknown, missing)

        bulk.append(BulkCase(**item))
```

[▲ Back to top](#-table-of-contents)

---

### The columns of a CSV

The header names the arguments of `BulkCase`, and the delimiter is `;` when the header has `;` and no `,`.
Only `class_name` is required in the header; a column that is missing is the same as an empty cell. The spaces around the names in the header are ignored (`class_name, default`). A header that is only `class_name` is a table of one column, so a constant on its own row has no `default` and is refused.

| Column | Cell | Empty cell or no column |
|--------|------|-------------------------|
| `class_name` | the name of the class | an error: a class needs a name |
| `default` | a number, `true`/`false`, or text; read by the type of the row | no default (an error for a constant) |
| `value_type` | `int`, `str`, `float` or `bool`, in any case | the type is inferred from `default` |
| `validate`, `logic`, `decompose` | must be empty: a text cannot hold a function | no rule |
| `return_instance`, `as_atom` | `true`, `1` or `yes` in any case turns it on; any other word turns it off | off |
| `mutable` | the same words | **on**, like the default of `BulkCase` |

```python
text = "class_name;default;value_type;return_instance;mutable\nWidth;2;int;true;false\nName;abc;str;;"
width, name = create_simple_object_bulk(text)
width.value                   # -> 2
name().value                  # -> 'abc'
width.value = 5               # -> raises: mutable is false, so the instance is immutable
create_simple_object_bulk("class_name,default,logic\nWidth,2,lambda: 1")   # -> raises: a CSV cannot hold a function
create_simple_object_bulk("class_name,default,value_type\nWidth,2,decimal")  # -> raises: decimal is not one of the four types
```

💡 A row with no `value_type` reads `default` as an `int` if it can, then as a `float`, then as text. Give
the type when `7` has to stay text.

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
| `OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR` | `SimpleRuntimeError` | `ValueError` | A CSV cell of `validate`, `logic` or `decompose` is not empty. |
| `OBJECT_BULK_DATA_NOT_LIST_ERROR` | `SimpleRuntimeError` | `ValueError` | JSON or YAML decodes to something that is not a list. |
| `OBJECT_BULK_DECODE_FAILED_ERROR` | `SimpleRuntimeError` | `ValueError` | The text is not valid JSON or YAML. |
| `OBJECT_BULK_DICT_NOT_VALID_ERROR` | `SimpleRuntimeError` | `TypeError` | A dictionary has a key that `BulkCase` does not have as an argument, or has no `class_name`. |
| `OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR` | `SimpleRuntimeError` | `TypeError` | A runner for a sequence gets something that is not a list or tuple. |
| `OBJECT_BULK_INPUT_NOT_STR_ERROR` | `SimpleRuntimeError` | `TypeError` | A runner for CSV, JSON or YAML gets something that is not a string. |
| `OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR` | `SimpleRuntimeError` | `TypeError` | An item of a list of cases is not a `BulkCase`. |
| `OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR` | `SimpleRuntimeError` | `TypeError` | An item of a list of dictionaries (also the items of a JSON or YAML list) is not a dictionary. |
| `OBJECT_BULK_TABLE_ROW_NOT_SEQUENCE_ERROR` | `SimpleRuntimeError` | `TypeError` | A row of a table is not a sequence. |
| `OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR` | `SimpleRuntimeError` | `ValueError` | A cell of `value_type` names no supported type. |
| `OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR` | `SimpleRuntimeError` | `TypeError` | The first item of a sequence is not a `BulkCase`, a dict or a table row. |
| `OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR` | `SimpleRuntimeError` | `TypeError` | `source` is neither a list or tuple nor a string. |
| `OBJECT_BULK_YAML_IMPORT_FAILED_ERROR` | `SimpleRuntimeError` | `ImportError` | YAML is read and `PyYAML` is not installed. |

The cases are created by [`create_simple_object`](README_OBJECT_AUTOMATE_CREATORS.md#errors-of-this-package), so a case
that is not valid ends in the errors of the creators.

[⬅️ Back to main README](../README.md#-bulk--many-classes-at-once)
