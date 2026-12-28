// The rink. All of the ice is slippery: you keep going the way you were going, and stopping or turning takes a while.
// The floor is made of Treyarch's slippery clip, and ForceSlick tells the game the same thing about each player on it, so
// it doesn't depend on the floor alone. The rubber mats inside both doors grip.

#using scripts\codescripts\struct;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#namespace dea_rink;

#define MAT_LONG 48		// half of a mat, along the boards
#define MAT_DEEP 16		// half of a mat, out from the boards

function start()
{
	corners = struct::get_array( "rink_corner", "targetname" );
	level.rink_low = corners[ 0 ].origin;
	level.rink_high = corners[ 0 ].origin;

	foreach ( corner in corners )
	{
		if ( corner.origin[ 0 ] > level.rink_high[ 0 ] )
		{
			level.rink_high = corner.origin;
		}

		if ( corner.origin[ 0 ] < level.rink_low[ 0 ] )
		{
			level.rink_low = corner.origin;
		}
	}

	level.rink_mats = struct::get_array( "rink_mat", "targetname" );
	level thread watch();
}

function watch()
{
	while ( true )
	{
		foreach ( player in GetPlayers() )
		{
			slick = IsAlive( player ) && player on_the_ice();

			if ( slick != IS_TRUE( player.on_the_ice ) )
			{
				player.on_the_ice = slick;
				player ForceSlick( slick );
			}
		}

		wait 0.05;
	}
}

// self = a player
function on_the_ice()
{
	at = self.origin;

	if ( at[ 0 ] < level.rink_low[ 0 ] || at[ 0 ] > level.rink_high[ 0 ] || at[ 1 ] < level.rink_low[ 1 ] || at[ 1 ] > level.rink_high[ 1 ] )
	{
		return false;
	}

	if ( at[ 2 ] < level.rink_low[ 2 ] - 12 || at[ 2 ] > level.rink_low[ 2 ] + 110 )
	{
		return false;
	}

	foreach ( mat in level.rink_mats )
	{
		if ( Abs( at[ 0 ] - mat.origin[ 0 ] ) < MAT_LONG && Abs( at[ 1 ] - mat.origin[ 1 ] ) < MAT_DEEP )
		{
			return false;
		}
	}

	return true;
}
