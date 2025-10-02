import React, { useState } from 'react'
import { X, ChevronLeft, ChevronRight, Camera, Download } from 'lucide-react'
import { TrekImage } from '../../types'

interface ImageGalleryProps {
  images: TrekImage[]
  trekName: string
}

const ImageGallery: React.FC<ImageGalleryProps> = ({ images, trekName }) => {
  const [selectedImageIndex, setSelectedImageIndex] = useState<number | null>(null)
  const [isFullscreen, setIsFullscreen] = useState(false)

  if (!images || images.length === 0) {
    return (
      <div className="bg-gray-100 rounded-lg p-12 text-center">
        <Camera className="h-16 w-16 text-gray-400 mx-auto mb-4" />
        <p className="text-gray-500 text-lg">No images available for this trek</p>
      </div>
    )
  }

  const openFullscreen = (index: number) => {
    setSelectedImageIndex(index)
    setIsFullscreen(true)
  }

  const closeFullscreen = () => {
    setIsFullscreen(false)
    setSelectedImageIndex(null)
  }

  const nextImage = () => {
    if (selectedImageIndex !== null) {
      setSelectedImageIndex((selectedImageIndex + 1) % images.length)
    }
  }

  const prevImage = () => {
    if (selectedImageIndex !== null) {
      setSelectedImageIndex(selectedImageIndex === 0 ? images.length - 1 : selectedImageIndex - 1)
    }
  }

  const downloadImage = (imageUrl: string, caption: string) => {
    const link = document.createElement('a')
    link.href = imageUrl
    link.download = `${trekName}-${caption || 'image'}.jpg`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  // Sort images by order, with primary image first
  const sortedImages = [...images].sort((a, b) => {
    if (a.is_primary && !b.is_primary) return -1
    if (!a.is_primary && b.is_primary) return 1
    return a.order - b.order
  })

  return (
    <>
      {/* Main Gallery Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {sortedImages.map((image, index) => (
          <div
            key={image.id}
            className="relative group cursor-pointer rounded-lg overflow-hidden shadow-md hover:shadow-lg transition-shadow duration-200"
            onClick={() => openFullscreen(index)}
          >
            <div className="aspect-w-16 aspect-h-12 bg-gray-200">
              <img
                src={image.image}
                alt={image.caption || `${trekName} - Image ${index + 1}`}
                className="w-full h-48 object-cover group-hover:scale-105 transition-transform duration-200"
                loading="lazy"
              />
            </div>
            
            {/* Overlay */}
            <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-30 transition-all duration-200 flex items-center justify-center">
              <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                <div className="bg-white bg-opacity-90 rounded-full p-2">
                  <Camera className="h-6 w-6 text-gray-700" />
                </div>
              </div>
            </div>

            {/* Primary Badge */}
            {image.is_primary && (
              <div className="absolute top-2 left-2 bg-blue-600 text-white px-2 py-1 rounded-full text-xs font-medium">
                Primary
              </div>
            )}

            {/* Caption */}
            {image.caption && (
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black to-transparent p-3">
                <p className="text-white text-sm font-medium truncate">
                  {image.caption}
                </p>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Fullscreen Modal */}
      {isFullscreen && selectedImageIndex !== null && (
        <div className="fixed inset-0 z-50 bg-black bg-opacity-90 flex items-center justify-center">
          <div className="relative max-w-7xl max-h-full p-4">
            {/* Close Button */}
            <button
              onClick={closeFullscreen}
              className="absolute top-4 right-4 z-10 bg-black bg-opacity-50 text-white rounded-full p-2 hover:bg-opacity-70 transition-colors"
            >
              <X className="h-6 w-6" />
            </button>

            {/* Navigation Buttons */}
            {images.length > 1 && (
              <>
                <button
                  onClick={prevImage}
                  className="absolute left-4 top-1/2 transform -translate-y-1/2 z-10 bg-black bg-opacity-50 text-white rounded-full p-2 hover:bg-opacity-70 transition-colors"
                >
                  <ChevronLeft className="h-6 w-6" />
                </button>
                <button
                  onClick={nextImage}
                  className="absolute right-4 top-1/2 transform -translate-y-1/2 z-10 bg-black bg-opacity-50 text-white rounded-full p-2 hover:bg-opacity-70 transition-colors"
                >
                  <ChevronRight className="h-6 w-6" />
                </button>
              </>
            )}

            {/* Main Image */}
            <div className="relative">
              <img
                src={sortedImages[selectedImageIndex].image}
                alt={sortedImages[selectedImageIndex].caption || `${trekName} - Image ${selectedImageIndex + 1}`}
                className="max-w-full max-h-[80vh] object-contain rounded-lg"
              />
              
              {/* Image Info */}
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black to-transparent p-4 rounded-b-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-white text-lg font-medium">
                      {sortedImages[selectedImageIndex].caption || `${trekName} - Image ${selectedImageIndex + 1}`}
                    </p>
                    <p className="text-gray-300 text-sm">
                      {selectedImageIndex + 1} of {images.length}
                    </p>
                  </div>
                  
                  {/* Download Button */}
                  <button
                    onClick={() => downloadImage(
                      sortedImages[selectedImageIndex].image,
                      sortedImages[selectedImageIndex].caption || `image-${selectedImageIndex + 1}`
                    )}
                    className="bg-white bg-opacity-20 text-white rounded-full p-2 hover:bg-opacity-30 transition-colors"
                  >
                    <Download className="h-5 w-5" />
                  </button>
                </div>
              </div>
            </div>

            {/* Thumbnail Strip */}
            {images.length > 1 && (
              <div className="flex space-x-2 mt-4 overflow-x-auto">
                {sortedImages.map((image, index) => (
                  <button
                    key={image.id}
                    onClick={() => setSelectedImageIndex(index)}
                    className={`flex-shrink-0 w-16 h-16 rounded-lg overflow-hidden ${
                      index === selectedImageIndex ? 'ring-2 ring-blue-500' : 'opacity-60 hover:opacity-100'
                    } transition-all duration-200`}
                  >
                    <img
                      src={image.image}
                      alt={image.caption || `Thumbnail ${index + 1}`}
                      className="w-full h-full object-cover"
                    />
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </>
  )
}

export default ImageGallery
