def test_package_imports():
    import aeronetpy
    from aeronetpy import aeronet4lidar, plot, reader, typing, utils

    assert aeronetpy.reader is reader
    assert aeronetpy.aeronet4lidar is aeronet4lidar
    assert aeronetpy.plot is plot
    assert aeronetpy.typing is typing
    assert aeronetpy.utils is utils
