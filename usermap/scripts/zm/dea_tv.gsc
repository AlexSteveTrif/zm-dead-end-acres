// The old set in Julian's, with our own clips on it, over and over. The game plays one video at a time in the whole map, so the
// clips are one long video, and every surface with the texture dea_tv_screen shows it. tools/video.py makes it, and the sound of
// each clip. The video has no sound of its own, so this starts each clip's sound at the moment that clip comes on.
//
// VideoPrime, VideoStart and VideoStop are in Treyarch's guide to the script functions. None of its own scripts that come with the
// Mod Tools use them.

#using scripts\codescripts\struct;

#using scripts\shared\flag_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#namespace dea_tv;

#define FILM "dea_tv"	// zone\video\dea_tv.mkv, beside the built map
#define DARK 2			// seconds without a picture before it starts again. The game gets the start of the video ready in that time

function start()
{
	set = struct::get( "tv_set", "targetname" );

	if ( !isdefined( set ) )
	{
		return;
	}

	// When each clip comes on, in seconds, and when the last one is over. tools/video.py checks that these are right
	level.tv_times = [];
	level.tv_times[ 0 ] = 0;
	level.tv_times[ 1 ] = 5.03;
	level.tv_times[ 2 ] = 15.07;
	level.tv_times[ 3 ] = 25.1;
	level.tv_times[ 4 ] = 55.13;
	level.tv_times[ 5 ] = 65.07;

	speaker = Spawn( "script_origin", set.origin );

	level flag::wait_till( "initial_blackscreen_passed" );

	while ( true )
	{
		VideoPrime( FILM );
		wait DARK;

		VideoStart( FILM );
		began = GetTime();

		for ( k = 0; k < level.tv_times.size - 1; k++ )
		{
			wait_for( began, level.tv_times[ k ] );
			speaker PlaySound( "dea_tv_" + ( k + 1 ) );
		}

		wait_for( began, level.tv_times[ level.tv_times.size - 1 ] );
		VideoStop( FILM );
	}
}

// Waits until this many seconds after it began, so small delays never add up
function wait_for( n_began, n_seconds )
{
	while ( GetTime() < n_began + n_seconds * 1000 )
	{
		WAIT_SERVER_FRAME;
	}
}
