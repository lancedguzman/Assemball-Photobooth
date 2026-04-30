from django.shortcuts import render
from django.http import JsonResponse
from photobooth.models import PhotoSession, IndividualPhoto

def capture_ui(request):
    """Renders the HTML specific to 1x3 photos"""
    return render(request, 'photo_ui.html')


def process_request(request):
    """
    Saves 3 distinct photos individually.
    Does NOT create the final collage yet.
    """
    if request.method == 'POST':
        files = request.FILES.getlist('webcam_images[]')
        
        if len(files) != 3:
             return JsonResponse({'status': 'error', 'message': 'Need exactly 3 photos.'})

        # 1. Create a blank session (Collage type)
        # Note: final_file is left empty for now!
        session = PhotoSession.objects.create(session_type='collage')
        
        # 2. Save each photo individually to the database
        for i, file_data in enumerate(files):
            IndividualPhoto.objects.create(
                session=session,
                image=file_data,
                index=i
            )
        
        # 3. Return ID so JS can redirect to /review/
        return JsonResponse({'status': 'success', 'session_id': session.id})

    return JsonResponse({'status': 'error'})
