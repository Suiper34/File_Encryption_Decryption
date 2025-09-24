from os import path
from docx import Document

alphabets: list[str] = [
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l',
    'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']

upper_case: list[str] = [
    'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O',
    'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z'
]

numbers: list[str] = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']


def caesarCipher(file_path: str, shiftNum: int, cryptType: int | str,
                 crypted_file_path: str | None = None) -> str:
    """
    Apply a Caesar cipher to a text file or a .docx and write the result to
    crypted_file_path.

    - file_path: path to an existing file (.txt or .docx).
    - shiftNum: integer shift (can be negative to shift backwards).
    - cryptType: 1 or 'encode' to encode, 2 or 'decode' to decode.
    - crypted_file_path: path for the output file.

    Returns the path to the written crypted file.
    """

    if not isinstance(file_path, str) or not path.isfile(file_path):
        raise FileNotFoundError(f'Input file not found: {file_path}')

    # determine extension
    _, extension = path.splitext(file_path)
    extension = extension.lower()

    # reject formats not processed as text
    if extension in ('.pdf', '.jpg', '.jpeg', '.png', '.gif', '.exe', '.dll'):
        raise ValueError(
            f'Unsupported file type "{extension}".')

    try:
        shift_num = int(shiftNum)
    except Exception:
        raise ValueError(f'shiftNum must be an integer, got: {shiftNum}')

    if isinstance(cryptType, str):
        crypt_type = cryptType.strip().lower()
        if crypt_type in ('1', 'encode'):
            crypt = 1
        elif crypt_type in ('2', 'decode'):
            crypt = 2
        else:
            raise ValueError(f'Invalid crypt type string: {cryptType}')
    elif isinstance(cryptType, int):
        if cryptType not in (1, 2):
            raise ValueError(
                f'Crypt type must be 1(encode) or 2(decode), got: {cryptType}')
        crypt = cryptType
    else:
        raise ValueError(f'Invalid crypt type: {type(cryptType)}')

    is_encode: bool = crypt == 1

    def shift_index(
            char_original_index: int, list_length: int, encode: bool) -> int:
        return (char_original_index + shift_num) % list_length if encode else (
            char_original_index - shift_num) % list_length

    def crypt_text(text: str) -> str:
        crypted_chars: list[str] = []
        for char in text:
            if char in upper_case:
                char_index = upper_case.index(char)
                crypted_chars.append(
                    upper_case[shift_index(
                        char_index, len(upper_case), is_encode)]
                )
            elif char in numbers:
                char_index = numbers.index(char)
                crypted_chars.append(
                    numbers[shift_index(char_index, len(numbers), is_encode)])
            elif char in alphabets:
                char_index = alphabets.index(char)
                crypted_chars.append(
                    alphabets[shift_index(
                        char_index, len(alphabets), is_encode)]
                )
            else:
                crypted_chars.append(char)
        return ''.join(crypted_chars)

    print(
        f'Processing file: {file_path} \
            ({"encode" if is_encode else "decode"}, shift={shift_num})'
    )

    # handling for .docx files using python-docx
    if extension == '.docx':
        doc = Document(file_path)
        new_doc = Document()

        # process paragraphs in .docx
        for a_paragraph in doc.paragraphs:
            new_doc.add_paragraph(crypt_text(a_paragraph.text))

        # create tables with the same dimensions and process cell texts
        for table in doc.tables:
            rows: int = len(table.rows)
            cols: int = len(table.columns) if len(table.columns) > 0 else 0

            # skip if unusual table structure
            if cols == 0:
                continue

            new_table = new_doc.add_table(rows=rows, cols=cols)

            # apply style if present
            try:
                new_table.style = table.style or None
            except Exception:
                pass

            for i, row in enumerate(table.rows):
                for j, cell in enumerate(row.cells):
                    new_table.rows[i].cells[j].text = crypt_text(cell.text)

        if crypted_file_path is None:
            crypted_file_path = path.join(path.dirname(
                file_path), 'encrypted_user_file.docx')

        new_doc.save(crypted_file_path)
        print(
            f'.docx processing complete.\n \
                Output written to: {crypted_file_path}')
        return crypted_file_path

    with open(file_path, 'r', encoding='utf-8', errors='replace') as user_file:
        file_content: list[str] = user_file.readlines()

    new_file_content: list[str] = [
        crypt_text(a_line) for a_line in file_content]

    if crypted_file_path is None:
        crypted_file_path = path.join(path.dirname(
            file_path), 'encrypted_user_file.txt')

    with open(crypted_file_path, 'w', encoding='utf-8', errors='replace'
              ) as crypted_file:
        crypted_file.writelines(new_file_content)

    print(
        f'Text file processing complete!...Output written to:\n \
            {crypted_file_path}')
    return crypted_file_path

