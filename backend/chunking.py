from tree_sitter_languages import get_language, get_parser

def chunk_file(file_path, code_content):
    """
    Parses a file and returns a list of code chunks (functions/classes).
    """
    # 1. Determine language based on extension
    # (For this MVP, we are assuming everything is JavaScript/TypeScript)
    try:
        language = get_language('javascript')
        parser = get_parser('javascript')
    except Exception as e:
        # If language isn't supported, just return the whole file as one chunk
        return [{"name": "file", "code": code_content}]

    # 2. Parse the code
    tree = parser.parse(bytes(code_content, "utf8"))

    # 3. Define the "Query" - What are we looking for?
    # We want: Functions, Methods (inside classes), and Class definitions.
    query_scm = """
    (function_declaration) @function
    (method_definition) @method
    (class_declaration) @class
    """
    
    query = language.query(query_scm)
    captures = query.captures(tree.root_node)

    chunks = []
    
    # 4. Extract the text for each captured node
    for node, tag in captures:
        # Tree-sitter works with byte indices
        start_byte = node.start_byte
        end_byte = node.end_byte
        chunk_text = code_content.encode('utf8')[start_byte:end_byte].decode('utf8')
        
        # Get the name of the function/class if possible
        # (This is a simplified way; robust parsing would query the child 'identifier' node)
        chunks.append({
            "type": tag,
            "code": chunk_text,
            "start_line": node.start_point[0],
            "end_line": node.end_point[0]
        })

    # If no functions found, return the whole file (fallback)
    if not chunks:
        chunks.append({"type": "file_dump", "code": code_content})
        
    return chunks