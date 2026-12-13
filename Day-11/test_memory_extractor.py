from memory_extractor import extract_memory


# memory = extract_memory(
#     user_message=(
#         "I am Shyma. I am learning Newton's Law. "
#         "It is in my class 10 syllabus."
#     ),
#     assistant_message=(
#         "Hi Shyma, that's a useful thing to remember. "
#         "Do you want my help?"
#     )
# )

memory = extract_memory(
    user_message=(
        "What is the current time?"
    ),
    assistant_message=(
        "The current time is 10 pm"
    )
)


print("Extracted Memory:")
print(memory)
