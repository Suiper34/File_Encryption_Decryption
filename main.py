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


def caesarCipher(file_path: str, shiftNum: int, cryptType: str,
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
    extension: str = extension.lower()

    # reject formats not processed as text
    if extension in ('.pdf', '.jpg', '.jpeg', '.png', '.gif', '.exe', '.dll'):
        raise ValueError(
            f'Unsupported file type "{extension}".')

    if not isinstance(shiftNum, int):
        raise ValueError(f'shiftNum must be an integer, got: {shiftNum}')

    if isinstance(cryptType, str):
        crypt_type = cryptType.strip().lower()
        if crypt_type in ('1', 'encode'):
            crypt: int = 1
        elif crypt_type in ('2', 'decode'):
            crypt: int = 2
        else:
            raise ValueError(f'Invalid crypt type string: {cryptType}')
    else:
        raise ValueError(f'Invalid crypt type: {type(cryptType)}')

    is_encode: bool = crypt == 1

    def shift_index(
            char_original_index: int, list_length: int, encode: bool) -> int:
        """
        Handles both encoding and decoding by adjusting the index based on the
        shift number and the operation type.
        """
        return (char_original_index + shiftNum) % list_length if encode else (
            char_original_index - shiftNum) % list_length

    def crypt_text(text: str) -> str:
        """
        Encrypt or decrypt a string using the Caesar cipher.

        Args:
            text (str): The input text to encrypt or decrypt.

        Returns:
            str: The processed (encrypted/decrypted) text.
        """
        crypted_chars: list[str] = []
        for char in text:
            if char in upper_case:
                char_index: int = upper_case.index(char)
                crypted_chars.append(
                    upper_case[shift_index(
                        char_index, len(upper_case), is_encode)]
                )
            elif char in numbers:
                char_index: int = numbers.index(char)
                crypted_chars.append(
                    numbers[shift_index(char_index, len(numbers), is_encode)])
            elif char in alphabets:
                char_index: int = alphabets.index(char)
                crypted_chars.append(
                    alphabets[shift_index(
                        char_index, len(alphabets), is_encode)]
                )
            else:
                crypted_chars.append(char)
        return ''.join(crypted_chars)

    print(
        f'Processing file: {file_path} \
            ({"encode" if is_encode else "decode"}, shift={shiftNum})'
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
            crypted_file_path = path.join(
                path.dirname(file_path),
                'encrypted_user_file.docx' if is_encode else 'decrypted_user_file.docx')

        new_doc.save(crypted_file_path)
        print(
            f'\n.docx processing complete.\n \
                Output written to: {crypted_file_path}')
        return crypted_file_path

    with open(file_path, 'r', encoding='utf-8', errors='replace') as user_file:
        file_content: list[str] = user_file.readlines()

    new_file_content: list[str] = [
        crypt_text(a_line) for a_line in file_content]

    if crypted_file_path is None:
        crypted_file_path = path.join(
            path.dirname(file_path),
            'encrypted_user_file.txt' if is_encode else 'decrypted_user_file.txt')

    with open(crypted_file_path, 'w', encoding='utf-8', errors='replace'
              ) as crypted_file:
        crypted_file.writelines(new_file_content)

    print(
        f'\nText file processing complete!...Output written to:\n \
            {crypted_file_path}')
    return crypted_file_path


try:
    file_path: str = input(
        '\nEnter the path to your text file or file name:\n').strip()
    shift_input: int = int(input(
        '\nEnter the shift integer number (e.g. 9 or -12):\n'))
    crypt_input = input(
        '\nEnter 1 to encode or 2 to decode (or type "encode"/"decode"):\n'
    ).strip()

    crypted_file = caesarCipher(file_path, shift_input, crypt_input)
except Exception as e:
    print(f'Error: {e}')
