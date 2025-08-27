def print_red(*content, sep=', ', end='\n') -> None:

    output_content: str = ''

    ignore_sep_fag: bool = True
    for part in content:
        if ignore_sep_fag:
            ignore_sep_fag = False
        else:
            output_content += sep
        output_content += str(part)

    print(f'\033[31m{output_content}\033[0m', end=end)
