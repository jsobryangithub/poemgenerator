import wikipediaapi
import random
import sys

def get_random_wiki_text(topic, max_words=3000):
    """
    Fetches a Wikipedia article on a given topic and returns a random
    contiguous block of text up to max_words.
    
    Args:
        topic (str): The topic to search for on Wikipedia.
        max_words (int): The maximum number of words to return.

    Returns:
        str: A string containing the selected text or an error message.
    """
    
    # Initialize the Wikipedia API with a user-agent
    # Using a specific user-agent is good practice
    wiki_api = wikipediaapi.Wikipedia(
        user_agent='MyRandomTextExtractor/1.0 (merlin@example.com)',
        language='en'
    )
    
    # Get the page
    page = wiki_api.page(topic)
    
    # Check if the page exists
    if not page.exists():
        return f"Error: Page '{topic}' does not exist on Wikipedia."
        
    # Get the full text of the page
    text = page.text
    
    if not text:
        return f"Error: Page '{topic}' exists but contains no text (it might be a disambiguation page)."
        
    # Split the text into a list of words
    words = text.split()
    word_count = len(words)
    
    if word_count == 0:
        return f"Error: Page '{topic}' contains no parsable words."
        
    # If the text is within the limit, return all of it
    if word_count <= max_words:
        print(f"(Article '{topic}' has {word_count} words, which is within the limit.)")
        return " ".join(words)
    
    # If the text is longer, select a random starting point
    # We subtract max_words from word_count to ensure the selection
    # doesn't go out of bounds.
    start_index = random.randint(0, word_count - max_words - 1)
    end_index = start_index + max_words
    
    # Get the selected slice of words and join them back into a string
    selected_words = words[start_index:end_index]
    return " ".join(selected_words)

def main():
    """
    Main function to run the script.
    """
    # Get user input
    try:
        topic = input("Enter a Wikipedia topic: ")
    except EOFError:
        print("\nNo input provided. Exiting.")
        sys.exit(1)
    
    if not topic:
        print("No topic entered. Exiting.")
        return

    print(f"\nSearching for '{topic}' on Wikipedia...")
    
    # Get and print the text
    result_text = get_random_wiki_text(topic)
    
    print("\n--- Randomly Selected Text ---")
    print(result_text)
    print("\n---------------------------------")
    # We check if it's an error message before printing word count
    if not result_text.startswith("Error:"):
        print(f"(Word count: {len(result_text.split())})")

if __name__ == "__main__":
    # Before running this script, you must install the 'wikipedia-api' library:
    # pip install wikipedia-api
    
    main()
