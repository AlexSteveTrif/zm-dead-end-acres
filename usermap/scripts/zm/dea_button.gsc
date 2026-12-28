// Something you can hold the use button on. The game only lets you use one if you can see its middle, so it has to hang in
// open air, clear of the floor, the tables and everything else. Treyarch's own hang 12 to 60 units up for the same reason.
// Our first burgers had theirs under the table, and nobody could pick one up.

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#namespace dea_button;

#define BUTTON_HEIGHT 40	// above the floor: between your knees and your chest, so it works crouched too
#define BUTTON_TALL 72
#define HOLD_CHECKS 6		// twenty of these a second

// v_floor: a spot on the floor where somebody can stand
function make( v_floor, n_radius )
{
	trig = Spawn( "trigger_radius_use", v_floor + ( 0, 0, BUTTON_HEIGHT ), 0, n_radius, BUTTON_TALL );
	trig TriggerIgnoreTeam();
	trig SetCursorHint( "HINT_NOICON" );

	return trig;
}

// A second way to press it, for the ones the game can't go on without: stand close, and hold the button for a moment.
// It doesn't matter what is in the way
// self = a button
function also_by_hand( n_reach )
{
	self endon( "death" );

	while ( true )
	{
		wait 0.05;

		foreach ( player in GetPlayers() )
		{
			held = 0;

			while ( isdefined( player ) && player UseButtonPressed() && player is_near( self.origin, n_reach ) )
			{
				held++;

				if ( held >= HOLD_CHECKS )
				{
					self notify( "trigger", player );
					wait 1;
					break;
				}

				wait 0.05;
			}
		}
	}
}

// self = a player
function is_near( v_button, n_reach )
{
	return Distance2D( self.origin, v_button ) < n_reach && Abs( self.origin[ 2 ] + BUTTON_HEIGHT - v_button[ 2 ] ) < 48;
}
