import asyncio
from datetime import datetime

from task._models.custom_content import Attachment
from task._utils.constants import API_KEY, DIAL_URL, DIAL_CHAT_COMPLETIONS_ENDPOINT
from task._utils.bucket_client import DialBucketClient
from task._utils.model_client import DialModelClient
from task._models.message import Message
from task._models.role import Role

class Size:
    """
    The size of the generated image.
    """
    square: str = '1024x1024'
    height_rectangle: str = '1024x1792'
    width_rectangle: str = '1792x1024'


class Style:
    """
    The style of the generated image. Must be one of vivid or natural.
     - Vivid causes the model to lean towards generating hyper-real and dramatic images.
     - Natural causes the model to produce more natural, less hyper-real looking images.
    """
    natural: str = "natural"
    vivid: str = "vivid"


class Quality:
    """
    The quality of the image that will be generated.
     - ‘hd’ creates images with finer details and greater consistency across the image.
    """
    standard: str = "standard"
    hd: str = "hd"

async def _save_images(attachments: list[Attachment]):
    # TODO:
    #  1. Create async context manager: async with DialBucketClient(api_key=API_KEY, base_url=DIAL_URL) as bucket_client:
    async with DialBucketClient(api_key=API_KEY, base_url=DIAL_URL) as bucket_client:
    #  2. Inside context manager, loop through attachments: for attachment in attachments:
        for attachment in attachments:
    #  3. Check if attachment is image: if attachment.type and attachment.type == 'image/png':
            if attachment.type and attachment.type == 'image/png':
    #  4. Download image: image_data = await bucket_client.get_file(attachment.url) (returns bytes)
                image_data = await bucket_client.get_file(attachment.url)
    #  5. Create filename: filename = f"{datetime.now()}.png"
                filename = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S-%f')}.png" 
    #  6. Save image to file:
    #    - with open(filename, 'wb') as f:
    #    - f.write(image_data)
                with open(filename, 'wb') as f:
                    f.write(image_data)
    #  7. Print confirmation: print(f"Image saved: {filename}")
                print(f"Image saved: {filename}")


def start() -> None:
    # TODO:
    #  1. Create DialModelClient instance:
    #    - endpoint: DIAL_CHAT_COMPLETIONS_ENDPOINT
    #    - deployment_name: 'dall-e-3'
    #    - api_key: API_KEY
    #    - Store in variable: dalle_client
    dalle_client = DialModelClient(endpoint=DIAL_CHAT_COMPLETIONS_ENDPOINT, deployment_name='dall-e-3', api_key=API_KEY)
    #  2. Set user input:
    #    - user_input = 'Sunny day on Bali' (or whatever you want to generate)
    user_input = 'Sunny day on Bali'
    #  3. Generate image: ai_message = dalle_client.get_completion(
    #                           messages=[Message(role=Role.USER, content=user_input)]
    #                     )
    ai_message = dalle_client.get_completion(messages=[Message(role=Role.USER, content=user_input)])
    #  4. Check for attachments and save:
    #    - if custom_content := ai_message.custom_content:
    #    - if attachments := custom_content.attachments:
    #    - asyncio.run(_save_images(attachments))
    if custom_content := ai_message.custom_content:
        if attachments := custom_content.attachments:
            asyncio.run(_save_images(attachments))
    #  5. Try to configure the picture for output via `custom_fields` parameter.
    #    - custom_fields={"size": Size.square, "style": Style.vivid, "quality": Quality.hd}
    #    - Documentation: See `custom_fields`. https://dialx.ai/dial_api#operation/sendChatCompletionRequest
    custom_fields = {
        "size": Size.square,
        "style": Style.vivid,
        "quality": Quality.hd
    }
    ai_message = dalle_client.get_completion(messages=[Message(role=Role.USER, content=user_input)], custom_fields=custom_fields)
    #  6. Optional: Test it with the 'imagegeneration@005' (Google image generation model)
    imagegeneration_client = DialModelClient(endpoint=DIAL_CHAT_COMPLETIONS_ENDPOINT, deployment_name='imagegeneration@005', api_key=API_KEY)
    user_input = 'Sunny day on Bali'
    ai_message = imagegeneration_client.get_completion(messages=[Message(role=Role.USER, content=user_input)])
    if custom_content := ai_message.custom_content:
        if attachments := custom_content.attachments:
            asyncio.run(_save_images(attachments))


start()
